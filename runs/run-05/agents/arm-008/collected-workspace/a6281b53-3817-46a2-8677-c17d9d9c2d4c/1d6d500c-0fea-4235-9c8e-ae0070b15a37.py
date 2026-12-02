import robot_resources as r,recording
print(recording.start_recording('Retract empty gripper after cube 2 missed grasp'))
with r.hardware() as bus:
 s=r.state(bus);T=r.tool_pose(s['joints']);xyz=T[:3,3].copy();xyz[2]=.13
 p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=T[:3,2]);print(r.move(bus,p['joints'],4,precision=True));print(r.move(bus,{'gripper':50},2))
print(recording.stop_recording(success=True,notes='Empty gripper retracted and opened; object remains on table'))