import robot_resources as r,recording
recording.start_recording(task='Retract empty gripper after cube 1 placement')
with r.hardware() as bus:
 s=r.state(bus);print('opening',s['joints']['gripper']);assert s['joints']['gripper']>45
 for xyz,tilt in [([.270,.001,.08],0),([.270,.001,.13],30)]:
  s=r.state(bus);p=r.cartesian_plan(xyz,s['joints'],s['limits'],tilt=tilt,roll=60,offset=[0,-.025,0]);print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=True,notes='Released cube 1 and retracted empty jaws')