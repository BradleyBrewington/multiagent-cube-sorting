import robot_resources as r,recording
recording.start_recording(task='Grasp cube1 and lift for retention')
with r.hardware() as bus:
 g=r.grip(bus);print('grip',g['feedback'],g['state']['joints'])
 s=r.state(bus);p=r.cartesian_plan([.25,.267,.13],s['joints'],s['limits'],tilt=45,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=False,notes='High lift test pending visual retention'))