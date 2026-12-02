import robot_resources as r,recording,json,numpy as np
print(recording.start_recording('Empty gripper vertical retreat from released cube2'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan(np.array(s['tip_xyz_m'])+[0,0,.08],s['joints'],s['limits'],axis=s['tip_axis_base']);m=r.move(bus,p['joints'],5,precision=True);print(json.dumps({'precision':m['precision'],'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'faults':m['state']['faults']}))
print(recording.stop_recording(bool(m['precision']['reached']),'Empty vertical retreat, no grasp'))