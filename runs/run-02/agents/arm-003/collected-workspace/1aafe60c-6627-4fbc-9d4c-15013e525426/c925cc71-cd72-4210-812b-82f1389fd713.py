import robot_resources as r,recording,numpy as np
recording.start_recording('Return empty arm003 to accepted parking after two failed grasps')
with r.hardware() as bus:
 target={'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':-20,'gripper':50}
 s=r.state(bus)
 print('path_min_tip_z',min(r.tool_pose({j:s['joints'][j]+t*(target[j]-s['joints'][j]) for j in r.JOINTS[:5]})[2,3] for t in np.linspace(0,1,30)))
 a=r.move(bus,target,9,precision=True);print(a['precision'])
recording.stop_recording(False,'Task unfinished; arm empty parked for peer progress')