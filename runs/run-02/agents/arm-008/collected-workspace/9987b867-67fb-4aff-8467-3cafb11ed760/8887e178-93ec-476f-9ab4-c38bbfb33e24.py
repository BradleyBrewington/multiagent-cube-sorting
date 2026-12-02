import robot_resources as r, recording, json
print(recording.start_recording('Move cube2 left toward arm004 for ascending spatial order'))
with r.hardware() as bus:
 s=r.state(bus); assert not any(s['faults'].values())
 p=r.cartesian_plan([.2624,-.0226,.14],s['joints'],s['limits'],tilt=30,roll=-13,offset=[0,-.0225,0])
 print('plan',json.dumps(p))
 print('move',json.dumps(r.move(bus,p['joints'],6,precision=True)))