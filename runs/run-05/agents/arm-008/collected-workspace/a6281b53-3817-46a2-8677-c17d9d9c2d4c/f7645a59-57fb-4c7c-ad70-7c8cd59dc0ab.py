import robot_resources as r,recording,json
print(recording.start_recording('Retract and park after cube 2 rightward relocation'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.276,-.020,.105],s['joints'],s['limits'],tilt=20,roll=15,offset=[0,-.030,0]);out=r.move(bus,p['joints'],4,precision=True);print(out)
 assert max(abs(out['requested'][j]-out['final'][j]) for j in p['joints'])<1.5
 s=r.state(bus);p=r.cartesian_plan([.275,-.054,.13],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(r.move(bus,p['joints'],4,precision=True))
 park=json.load(open('capabilities.json'))['parking_joints_deg'];print(r.move(bus,park,6,precision=True));print(r.move(bus,{'gripper':50},1));print(r.state(bus))
print(recording.stop_recording(success=True,notes='Cube 2 relocated rightward while supported on table. Empty arm returned to parking.'))