import robot_resources as r,recording,numpy as np
print(recording.start_recording('Cube2 retention test with orientation-preserving inward lift'))
with r.hardware() as b:
 s=r.state(b);T=r.tool_pose(s['joints']);p=r.cartesian_plan(T[:3,3]+[-.025,.012,.04],s['joints'],s['limits'],axis=T[:3,2],roll=-75);print(r.move(b,p['joints'],4,precision=True))
print(recording.stop_recording(success=False,notes='Short inward lift completed; checking retention visually.'))