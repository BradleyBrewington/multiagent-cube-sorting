import robot_resources as r, recording, numpy as np
recording.start_recording('Cube3 controlled pregrasp descent')
with r.hardware() as bus:
 s=r.state(bus);o=np.array([.8827607898283312,.4698227196950578,0])*.033
 p=r.cartesian_plan([.292135,-.066266,.065],s['joints'],s['limits'],tilt=20,roll=-44,offset=o)
 print(r.move(bus,p['joints'],3,precision=True))
recording.stop_recording(success=False,notes='Pregrasp waypoint; no grasp attempted yet')