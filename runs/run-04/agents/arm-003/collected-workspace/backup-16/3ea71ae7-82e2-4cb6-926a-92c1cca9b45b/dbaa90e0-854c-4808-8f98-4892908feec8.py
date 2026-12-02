import robot_resources as r,recording,numpy as np,time
recording.start_recording('Recover from unretained cube3 grasp')
with r.hardware() as bus:
 s=r.state(bus);p=r.cartesian_plan([.246,.043,.14],s['joints'],s['limits'],tilt=45,roll=-45,offset=(np.array([.88276,.46982,0])*.035).tolist());print(r.move(bus,p['joints'],4,precision=True));print(r.move(bus,{'gripper':50},2));time.sleep(1)
print(recording.stop_recording(success=True,notes='Empty gripper raised and reopened; cube3 remains on table'))