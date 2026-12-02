import robot_resources as r,recording,json,time
recording.start_recording('Park after cube3 released onto right handoff area')
with r.hardware() as bus:
 print(r.move(bus,{'gripper':50},2))
 p=json.load(open('capabilities.json'));print(r.move(bus,p['parking_joints_deg'],8,precision=True));time.sleep(1);print(r.state(bus)['joints'])
print(recording.stop_recording(success=True,notes='Parked empty; cube1 leftmost, cube3 on table at right overlap after slip'))