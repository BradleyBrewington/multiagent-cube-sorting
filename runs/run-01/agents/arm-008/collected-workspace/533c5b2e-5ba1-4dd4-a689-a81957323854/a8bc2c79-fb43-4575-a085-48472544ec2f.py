import robot_resources as r,recording,json,numpy as np
print(recording.start_recording('Cube2 bounded vertical lift for retention verification'))
with r.hardware() as bus:
 s=r.state(bus);xyz=np.array(s['tip_xyz_m'])+[0,0,.08];p=r.cartesian_plan(xyz,s['joints'],s['limits'],axis=s['tip_axis_base']);m=r.move(bus,p['joints'],6,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'faults':m['state']['faults']}))
print(recording.stop_recording(False,'Lift completed; awaiting camera verification before grasp verdict'))