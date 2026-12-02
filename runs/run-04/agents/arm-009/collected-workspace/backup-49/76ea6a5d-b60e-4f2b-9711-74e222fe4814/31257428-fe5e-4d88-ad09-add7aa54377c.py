import robot_resources as r,recording
recording.start_recording('Restage cube2 farther left across larger station gap')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.14,-.25,.10],s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],6,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.14,-.25,.028],s['joints'],s['limits'],tilt=35,roll=170,offset=[0,-.032,0]);print(r.move(bus,p['joints'],5,precision=True))
recording.stop_recording(success=False,notes='Tilted grasp alignment before closure')