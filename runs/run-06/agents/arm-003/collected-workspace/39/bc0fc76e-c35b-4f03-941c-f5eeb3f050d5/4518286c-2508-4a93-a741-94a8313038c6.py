import robot_resources as r,recording,numpy as np
with r.hardware() as b:
 recording.start_recording('Retract andpark after cube3 relay placement')
 s=r.state(b);p=r.cartesian_plan([.24,.22,.12],s['joints'],s['limits'],tilt=40,roll=-45,offset=[.0221,.01175,0]);a=r.move(b,p['joints'],seconds=7,precision=True);print(a)
 if max(abs(a['requested'][j]-a['final'][j]) for j in a['requested'])>5: raise RuntimeError('Retraction tracking error; stop beforepark')
 print(r.move(b,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50},seconds=14,precision=True))
 recording.stop_recording(success=True,notes='Cube3 placedinrelay, emptygripperretracted andparked')