import robot_resources as r, recording
print(recording.start_recording("Transfer retained cube4 high above sorted row to right of3"))
with r.hardware() as bus:
 m=r.move(bus,{"shoulder_pan":-28.415188,"shoulder_lift":-43.938367,"elbow_flex":33.848948,"wrist_flex":45.393078,"wrist_roll":0},15,precision=True)
 print(m["precision"]);print(m["state"]["tip_xyz_m"]);print(m["state"]["joints"])
print(recording.stop_recording(bool(m["precision"]["reached"]),"High transfer segment only; placement still pending"))
