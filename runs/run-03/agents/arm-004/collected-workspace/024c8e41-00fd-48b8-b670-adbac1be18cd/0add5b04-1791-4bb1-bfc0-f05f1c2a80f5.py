import robot_resources as r,recording
recording.start_recording('Approach repositioned cube4 with level aperture')
with r.hardware() as bus:
 print(r.move(bus,{'shoulder_pan':55,'wrist_roll':16,'gripper':55},seconds=6,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.175,-.19,.13],s['joints'],s['limits'],tilt=40,roll=16,offset=[-.005729,.024335,0]);print(r.move(bus,p['joints'],seconds=8,precision=True))
print(recording.stop_recording(success=False,notes='High approach to cube4; overall relay pending'))