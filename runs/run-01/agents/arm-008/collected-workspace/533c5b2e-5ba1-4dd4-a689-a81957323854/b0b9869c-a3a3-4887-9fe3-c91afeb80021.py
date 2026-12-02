import robot_resources as r,recording,json
print(recording.start_recording('Release cube2 at visually near-table handoff'))
with r.hardware() as bus:
 m=r.move(bus,{'gripper':50},3,precision=False);print(json.dumps({'joints':m['state']['joints'],'faults':m['state']['faults']}))
print(recording.stop_recording(True,'Gripper opened at near-table handoff; verify resting cube by cameras'))