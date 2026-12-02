import robot_resources as r,recording
recording.start_recording('Cube3 second approach corrected9mm forward and50mm height')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':10.10287,'shoulder_lift':-11.79806,'elbow_flex':50.32372,'wrist_flex':1.47825,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Approach only')