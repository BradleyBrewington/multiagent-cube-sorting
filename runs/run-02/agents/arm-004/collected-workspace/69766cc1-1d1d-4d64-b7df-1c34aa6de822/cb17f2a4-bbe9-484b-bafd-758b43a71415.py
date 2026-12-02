import robot_resources as r,numpy as np,recording
recording.start_recording('Cube2 seam handoff high shorter-radius approach')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.055,.36,.13],s['joints'],s['limits'],tilt=60,roll=16,offset=np.array([-.229174399,.973385378,0])*.024)
 m=r.move(bus,p['joints'],10,precision=True);print('precision',m['precision']);print('tip',m['state']['tip_xyz_m']);print('joints',m['state']['joints']);print('faults',m['state']['faults'])
recording.stop_recording(False,'High observation approach only, no grasp or descent')