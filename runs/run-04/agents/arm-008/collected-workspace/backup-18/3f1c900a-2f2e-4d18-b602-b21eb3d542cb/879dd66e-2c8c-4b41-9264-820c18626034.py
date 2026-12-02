import robot_resources as r,recording,numpy as np
recording.start_recording('Cube2 short lateral segment preserving world jaw orientation')
with r.hardware() as bus:
 s=r.state(bus);roll=s['joints']['wrist_roll'];delta=roll-s['joints']['shoulder_pan']
 for i in range(8):
  p=r.cartesian_plan([.19,-.18,.060],s['joints'],s['limits'],tilt=0,roll=roll,offset=[0,-.032,0]);roll=p['joints']['shoulder_pan']+delta
 print('target',p['joints'],'axis',p['aperture_axis_base']);print(r.move(bus,p['joints'],7,precision=True));print(r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='World-oriented segment complete; retention check follows'))