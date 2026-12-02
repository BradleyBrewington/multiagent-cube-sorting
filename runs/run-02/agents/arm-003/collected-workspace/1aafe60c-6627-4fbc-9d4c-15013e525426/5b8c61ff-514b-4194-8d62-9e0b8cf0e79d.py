import robot_resources as r,recording
recording.start_recording('Cube3 tilt30 visual descent to75mm midpoint')
with r.hardware() as bus:
 a=r.move(bus,{'shoulder_pan':11.30293,'shoulder_lift':-9.20822,'elbow_flex':19.99639,'wrist_flex':49.21564,'wrist_roll':-43},3,precision=True);print(a['precision'])
recording.stop_recording(False,'Approach only')