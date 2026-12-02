import robot_resources as r, recording,json
print(recording.start_recording('Relay numbered cube 1 left to arm004'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.187,.192,.13],s['joints'],s['limits'],tilt=30,roll=0,offset=[0,-.025,0]);print(json.dumps(p));print(r.move(bus,p['joints'],4,precision=True));print(r.state(bus))