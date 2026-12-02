import robot_resources as r,recording
recording.start_recording('Release cube3 at visually checked near-table right rear staging')
with r.hardware() as bus:
 a=r.move(bus,{'gripper':50},2,precision=True);print(a['state']['joints'])
recording.stop_recording(False,'Released; camera assessment of placed cube follows')