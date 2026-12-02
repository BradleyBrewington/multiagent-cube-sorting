import robot_resources as r,recording
recording.start_recording('Release cube2 at visually near-supported left slot')
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},2,precision=True);print(m['state']['joints'])
recording.stop_recording(False,'Release done; final stable placement awaits camera confirmation')