import robot_resources as r, recording
recording.start_recording('Cube2 approach to upper side contact height')
with r.hardware() as bus:
 s=r.state(bus);ik=r.solve([.1949,.1611,.060],[.44468,.54132,-.71361],s['joints'],s['limits'],roll=0,offset=[0,-.03,0]);assert ik['usable_kinematically'];m=r.move(bus,ik['joints'],3,precision=True);print(m['precision']);print(m['state']['joints']);print(m['state']['tip_xyz_m'])
recording.stop_recording(False,'Approach only; no closure')