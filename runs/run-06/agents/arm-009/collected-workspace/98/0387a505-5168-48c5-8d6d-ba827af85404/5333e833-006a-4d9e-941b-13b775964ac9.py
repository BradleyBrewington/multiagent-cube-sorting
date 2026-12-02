import robot_resources as r,recording
recording.start_recording('Clear delivered cube2 and park arm009')
with r.hardware() as b:
 for xyz,t in [([.15,-.375,.12],60),([.18,-.22,.15],45)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=t,roll=90,offset=[0,-.027,0]);print(r.move(b,p['joints'],8,precision=True))
 print(r.move(b,{'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':.22},9,precision=True))
recording.stop_recording(success=True,notes='Cube2 delivered on table at left seam; arm009 parked; final sorting pending receiver004')