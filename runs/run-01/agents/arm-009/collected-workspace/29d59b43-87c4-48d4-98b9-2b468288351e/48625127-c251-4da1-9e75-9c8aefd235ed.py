import robot_resources as r, recording
print(recording.start_recording("Release cube4 at final sorted position right of3"))
with r.hardware() as bus:
 m=r.move(bus,{"gripper":50},2,precision=True);print(m["precision"]);print(m["state"]["joints"])
print(recording.stop_recording(False,"Opened at near-table placement; visual settled verdict pending"))
