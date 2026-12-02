import robot_resources as r, recording
recording.start_recording('Cube2 visual lateral alignment away from fixed jaw and 15mm descent')
with r.hardware() as bus:
 s=r.state(bus);ik=r.solve([.1889,.1664,.045],[.44468,.54132,-.71361],s['joints'],s['limits'],roll=0,offset=[0,-.03,0]);assert ik['usable_kinematically'];print(ik['joints']);m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Alignment segment; no closure')