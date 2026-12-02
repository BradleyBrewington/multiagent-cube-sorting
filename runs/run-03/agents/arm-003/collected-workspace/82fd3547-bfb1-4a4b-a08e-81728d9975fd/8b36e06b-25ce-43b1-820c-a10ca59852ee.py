import robot_resources as r,recording
recording.start_recording(task='Grasp cube4 with level jaw plane')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.182,.155,.027],s['joints'],s['limits'],tilt=0,roll=0,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2,precision=True))
 g=r.grip(bus);print('grip',g['feedback'],g['state']['joints'])
 s=r.state(bus);p=r.cartesian_plan([.182,.155,.075],s['joints'],s['limits'],tilt=0,roll=0,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=2,precision=True))
print(recording.stop_recording(success=False,notes='Cube4 lift for visual verification'))