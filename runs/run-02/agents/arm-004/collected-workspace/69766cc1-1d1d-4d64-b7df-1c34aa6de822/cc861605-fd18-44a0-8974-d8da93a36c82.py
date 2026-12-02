import robot_resources as r,numpy as np,recording
recording.start_recording('Empty parking after cube3 transfer')
with r.hardware() as bus:
 s=r.state(bus);t={'shoulder_pan':13.05,'shoulder_lift':-92.66,'elbow_flex':80,'wrist_flex':25.23,'wrist_roll':39.43,'gripper':50}
 pts=[r.tool_pose({j:s['joints'][j]+f*(t[j]-s['joints'][j]) for j in t})[:3,3] for f in np.linspace(0,1,41)]
 print('minimum_tip_z',min(p[2] for p in pts))
 assert min(p[2] for p in pts)>.12
 m=r.move(bus,t,8,precision=True);print('precision',m['precision']);print('joints',m['state']['joints']);print('faults',m['state']['faults'])
recording.stop_recording(True,'Empty parking only')