import robot_resources as r,recording,json,numpy as np
recording.start_recording('Cube2 central pickup preparation from visually established fixedtip sidecontact')
with r.hardware() as bus:
 s=r.state(bus);a=np.array([.29,.14,0]);a=a/np.linalg.norm(a)*.5;a[2]=-np.sqrt(.75)
 sol=r.solve([.29,.14,.13],a,s['joints'],s['limits'],roll=0);assert sol['usable_kinematically'];v=r.move(bus,sol['joints'],7,precision=True);print(json.dumps({'precision':v['precision'],'state':v['state']}))
 if v['precision']['reached']:print(json.dumps(r.move(bus,{'gripper':50},2)))
recording.stop_recording(False,'Prepared high open grasp; no closureyet')