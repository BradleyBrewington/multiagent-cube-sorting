import robot_resources as r
with r.hardware() as b:
 print(r.move(b,{'shoulder_pan':60},6,precision=True))