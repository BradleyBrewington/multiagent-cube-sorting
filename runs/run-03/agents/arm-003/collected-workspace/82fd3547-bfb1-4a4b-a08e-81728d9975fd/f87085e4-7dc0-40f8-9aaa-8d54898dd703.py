import robot_resources as r, recording
recording.start_recording(task='Approach cube1 at right relay')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.25,.267,.14],s['joints'],s['limits'],tilt=45,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=4,precision=True))
 s=r.state(bus);p=r.cartesian_plan([.25,.267,.07],s['joints'],s['limits'],tilt=45,roll=-45,offset=[.024,.013,0]);print(r.move(bus,p['joints'],seconds=3,precision=True))
print(recording.stop_recording(success=False,notes='Cube1 staged open above relay for visual alignment'))