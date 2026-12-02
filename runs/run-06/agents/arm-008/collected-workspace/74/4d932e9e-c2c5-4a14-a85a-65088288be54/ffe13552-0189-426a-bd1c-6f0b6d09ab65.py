import robot_resources as r,recording
print(recording.start_recording('Cube2 empty approach after confirmed receiver reach'))
with r.hardware() as b:
 for xyz,tilt,roll in [([.18,-.23,.14],50,0),([.278,-.02,.13],30,-20),([.278,-.02,.075],30,-20)]:
  s=r.state(b);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=roll,offset=[0,-.027,0]);o=r.move(b,p['joints'],5,precision=True);print(xyz,o)
  if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Stop tracking error')
 print(r.state(b))
print(recording.stop_recording(success=True,notes='Empty approach to hover only; no grasp attempted.'))