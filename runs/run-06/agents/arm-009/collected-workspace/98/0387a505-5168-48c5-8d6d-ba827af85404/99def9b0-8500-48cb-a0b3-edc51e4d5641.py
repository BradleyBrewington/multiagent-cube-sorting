import robot_resources as r,recording
recording.start_recording('Deeper visually aligned grasp of cube1')
with r.hardware() as b:
 print(r.move(b,{'gripper':50},2))
 for xyz in [[.290,.036,.10],[.290,.036,.025]]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.027,0]); print(r.move(b,p['joints'],6,precision=True))
 print(r.move(b,{'gripper':35},2))
recording.stop_recording(success=False,notes='Partially closed; checking contact alignment')