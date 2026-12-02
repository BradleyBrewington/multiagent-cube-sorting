import robot_resources as r,recording
with r.hardware() as b:
 recording.start_recording('Retract andpark after improvedrelay')
 s=r.state(b);p=r.cartesian_plan([.14,.30,.14],s['joints'],s['limits'],tilt=45,roll=-15,offset=[.0221,.01175,0]);a=r.move(b,p['joints'],seconds=8,precision=True);print(a)
 if max(abs(a['requested'][j]-a['final'][j]) for j in a['requested'])>5: raise RuntimeError('Tracking error beforepark')
 print(r.move(b,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},seconds=15,precision=True))
 recording.stop_recording(success=True,notes='Cube3 improvedrelay placed, armparked')