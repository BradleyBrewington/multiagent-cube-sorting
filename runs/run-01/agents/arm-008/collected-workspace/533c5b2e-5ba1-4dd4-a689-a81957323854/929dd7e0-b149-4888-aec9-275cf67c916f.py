import robot_resources as r,recording,json,numpy as np
print(recording.start_recording('Cube2 short10mm recovery lowering from measured pose, not target retry'))
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan(np.array(s['tip_xyz_m'])+[0,0,-.01],s['joints'],s['limits'],axis=s['tip_axis_base']);m=r.move(bus,p['joints'],3,precision=False);print(json.dumps({'joints':m['state']['joints'],'tip':m['state']['tip_xyz_m'],'error':m['tracking_error_deg_or_percent'],'faults':m['state']['faults']}))
print(recording.stop_recording(True,'Bounded10mm recovery lowering completed; exact target not pursued'))