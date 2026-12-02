import robot_resources as r,recording
print(recording.start_recording('Release cube3 right of cube1'))
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},2);print('opening',m['state']['joints']['gripper']);print('faults',m['state']['faults'])
recording.stop_recording(False,'Release awaiting camera verification')