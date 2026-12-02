import robot_resources as r, recording, numpy as np,json
recording.start_recording('Cube3 placement complete; empty retraction and parking')
with r.hardware() as bus:
 s=r.state(bus);o=np.array([.8827607898283312,.4698227196950578,0])*.033
 p=r.cartesian_plan([.292135,.013734,.12],s['joints'],s['limits'],tilt=20,roll=-44,offset=o)
 print('retract',r.move(bus,p['joints'],4,precision=True))
 s=r.state(bus);park=json.load(open('capabilities.json'))['parking_joints_deg']
 heights=[r.tool_pose({j:s['joints'][j]+f*(park[j]-s['joints'][j]) for j in park})[2,3] for f in np.linspace(0,1,51)]
 print('parking minimum nominal tip z',min(heights))
 if min(heights)<.09: raise RuntimeError('Parking sweep unexpectedly low')
 print('park',r.move(bus,park,6,precision=True))
recording.stop_recording(success=True,notes='Cube3 grasped, transferred 8cm camera-right, released; empty arm parked. Final image verification follows.')