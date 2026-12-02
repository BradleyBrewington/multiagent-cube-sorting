import robot_resources as r,recording
print(recording.start_recording('Cube2 recovery lateral jaw clearance and closure'))
with r.hardware() as b:
 s=r.state(b);p=r.cartesian_plan([.305,-.168,.035],s['joints'],s['limits'],tilt=45,roll=25,offset=[0,-.039,0]);o=r.move(b,p['joints'],3,precision=True);print(o)
 if max(abs(o['requested'][j]-o['final'][j]) for j in o['requested'])>4:raise RuntimeError('Tracking')
 print(r.grip(b))
print(recording.stop_recording(success=False,notes='Recovery closure completed after shifting fixed jaw outward; lift verification next.'))