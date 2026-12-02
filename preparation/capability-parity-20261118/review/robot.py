"""Client for the selected arm. Connection is in connection.json; no credentials here."""
import base64
import json
import os
from pathlib import Path
import shlex
import socket
import subprocess
import sys
from types import SimpleNamespace


def view_image(arguments):
    """Local coordinate-preserving image inspection; no robot connection."""
    import argparse
    import uuid
    from PIL import Image, ImageDraw
    parser = argparse.ArgumentParser(prog="robot.py view")
    parser.add_argument("image", type=Path)
    parser.add_argument("--crop", nargs=4, type=int, metavar=("LEFT","TOP","RIGHT","BOTTOM"))
    parser.add_argument("--scale", type=int, default=3)
    parser.add_argument("--grid", type=int, default=10, help="Grid spacing in original-image pixels")
    args = parser.parse_args(arguments)
    original = Image.open(args.image).convert("RGB")
    left,top,right,bottom = args.crop or (0,0,*original.size)
    if not (0 <= left < right <= original.width and 0 <= top < bottom <= original.height):
        raise ValueError("Crop must lie within the source image")
    if not 1 <= args.scale <= 8 or not 5 <= args.grid <= 200:
        raise ValueError("Scale must be 1..8 and grid spacing 5..200 pixels")
    if (right-left)*args.scale > 4096 or (bottom-top)*args.scale > 4096:
        raise ValueError("Rendered image exceeds 4096 pixels; use a smaller crop or scale")
    plain = original.crop((left,top,right,bottom)).resize(
        ((right-left)*args.scale,(bottom-top)*args.scale),Image.Resampling.NEAREST)
    annotated = plain.copy()
    draw = ImageDraw.Draw(annotated)
    for u in range((left//args.grid+1)*args.grid,right,args.grid):
        x=(u-left)*args.scale
        draw.line((x,0,x,plain.height),fill=(230,60,60))
        draw.text((x+2,2),str(u),fill="white",stroke_width=1,stroke_fill="black")
    for v in range((top//args.grid+1)*args.grid,bottom,args.grid):
        y=(v-top)*args.scale
        draw.line((0,y,plain.width,y),fill=(40,200,100))
        draw.text((2,y+2),str(v),fill="white",stroke_width=1,stroke_fill="black")
    stem=args.image.with_name(args.image.stem+"-view-"+uuid.uuid4().hex[:8])
    paths=[]
    for suffix,im in (("-plain.png",plain),("-grid.png",annotated)):
        path=stem.with_name(stem.name+suffix);im.save(path);paths.append(str(path.resolve()))
    print(json.dumps({"plain_image":paths[0],"grid_image":paths[1],
                      "source_image":str(args.image.resolve()),"crop_source_pixels":[left,top,right,bottom],
                      "scale":args.scale,"labels":"Original-image U,V pixels; red columns U, green rows V.",
                      "motion_commanded":False},indent=2))


def main():
    if sys.argv[1:2] == ["view"]:
        return view_image(sys.argv[2:])
    root = Path(__file__).resolve().parent
    cfg = json.loads((root/"connection.json").read_text())
    arguments = sys.argv[1:]
    if len(arguments) >= 2 and arguments[0] in ("ik-many", "align-features", "camera-jacobian", "execute-plan") and arguments[1] == "--file":
        if len(arguments) != 3:
            raise SystemExit("Usage: robot.py COMMAND --file input.json")
        arguments = [arguments[0], json.dumps(json.loads(Path(arguments[2]).read_text(encoding="utf-8-sig")))]
    environment = None
    if cfg.get("transport") == "unix-rpc":
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
            client.settimeout(100)
            client.connect(cfg["socket"])
            client.sendall(json.dumps(arguments).encode()+b"\n")
            with client.makefile("rb") as response:
                payload = response.readline(16*1024*1024+1)
            if len(payload) > 16*1024*1024 or not payload.endswith(b"\n"):
                raise RuntimeError("Robot RPC response exceeded limit or was incomplete")
            result = json.loads(payload)
            run = SimpleNamespace(returncode=result["returncode"], stdout=result["stdout"], stderr=result["stderr"])
    elif cfg.get("transport") == "workspace":
        workspace = Path(cfg.get("workspace", root))
        environment = dict(os.environ)
        environment.update(PYTHONPATH=str(workspace/"tools"), ARMFARM_WORKSPACE=str(workspace),
                           ARMFARM_RECORDING_SOCKET="/run/armfarm-recording-armfarm/control.sock",
                           ARMFARM_SETTINGS="/var/lib/armfarm/stations/armfarm/settings.json",
                           ARMFARM_ROBOT_ID=cfg["robot_id"], PYTHONDONTWRITEBYTECODE="1")
        command = ["/opt/armfarm/venv/bin/python", str(workspace/"tools/robot_resources.py"), *arguments]
    elif cfg.get("transport") == "local":
        command = ["arm-shell", "python", "tools/robot_resources.py", *arguments]
    else:
        remote = "arm-shell python tools/robot_resources.py " + shlex.join(arguments)
        command = ["ssh", "-F", cfg["ssh_config"], cfg["host"], remote]
    if cfg.get("transport") != "unix-rpc":
        run = subprocess.run(command,
                             capture_output=True, text=True, timeout=100, env=environment)
    if run.stderr:
        print(run.stderr, file=sys.stderr, end="")
    if run.returncode:
        raise SystemExit(run.returncode)
    if "--help" in arguments or "-h" in arguments:
        print(run.stdout, end="")
        return
    data = json.loads(run.stdout)
    for item in data.get("images", [data]):
        if "jpeg_base64" in item:
            path = root/(item["role"]+"-"+str(item["metadata"]["seq"])+".jpg")
            path.write_bytes(base64.b64decode(item.pop("jpeg_base64")))
            item["image"] = str(path)
    reference = root/"camera-coordinate-reference.png"
    if reference.exists() and any(item.get("role") == "top" for item in data.get("images",[])):
        data["images"].append({"role":"coordinate-reference","image":str(reference),
                               "definition":"Static projected world grid and axis lengths; not a scene observation."})
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
