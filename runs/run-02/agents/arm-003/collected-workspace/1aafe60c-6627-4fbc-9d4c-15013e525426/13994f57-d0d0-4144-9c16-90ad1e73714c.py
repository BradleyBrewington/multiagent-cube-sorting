import robot_resources as r,recording
recording.start_recording('Open empty gripper after visually failed cube3 lift')
with r.hardware() as bus:
 a=r.move(bus,{'gripper':60},2,precision=True);print(a['precision'])
recording.stop_recording(False,'Failed grasp recovery opening only')