import robot_resources as r,recording,json
recording.start_recording('Empty60mm retraction from final cube4 handoff')
with r.hardware() as bus:
 o=r.move(bus,{'shoulder_pan':-74.505448,'shoulder_lift':-.167611,'elbow_flex':43.500167,'wrist_flex':-19.903985,'wrist_roll':15.956044},5,precision=True)
 print(json.dumps({'precision':o['precision'],'q':o['state']['joints'],'xyz':o['state']['tip_xyz_m'],'faults':o['state']['faults']}))
recording.stop_recording(False,'Recovery only')