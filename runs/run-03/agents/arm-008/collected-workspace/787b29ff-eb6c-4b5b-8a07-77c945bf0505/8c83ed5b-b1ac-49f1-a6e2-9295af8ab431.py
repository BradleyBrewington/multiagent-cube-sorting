import robot_resources as r,recording,calibrate_workspace as c
recording.start_recording('Relieve gripper target and clear single overload while cube rests on table')
with r.hardware() as b:
 assert c.fault_bits(b,'gripper')==c.OVERLOAD
 print('temperature',c.read_register(b,'Present_Temperature','gripper'))
 b.sync_write('Goal_Position',b.sync_read('Present_Position',['gripper']))
 print('cleared',c.recover_overload(b,'gripper'))
 print(r.state(b)['faults'])
recording.stop_recording(success=True,notes='Relieved target to measured position before one documented overload recovery; no arm movement')