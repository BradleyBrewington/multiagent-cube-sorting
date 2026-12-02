import robot_resources as r,recording,json
print(recording.start_recording('Reopen after visually empty cube2 grasp'))
with r.hardware() as bus:
 m=r.move(bus,{'gripper':45},3,precision=True);print(json.dumps({'joints':m['state']['joints'],'faults':m['state']['faults']}))
print(recording.stop_recording(True,'Opened empty jaws after reported miss'))