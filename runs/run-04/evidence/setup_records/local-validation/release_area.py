import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'validation/astra-pens-20261118'));from remote_action import run
code='''from pens.runtime import remote
from pens.shared_area import SharedArea,parking_error
area=SharedArea(remote);before=area.snapshot()['sorting-table'];owner=before['owner']
assert owner and owner['run']=='0eb4265e-e3c7-4975-988a-55c9e924c731' and owner['arm']=='arm-008',before
for arm in ('arm-003','arm-004','arm-008','arm-009'):
 p=remote(arm,{'action':'preflight'},timeout=20);assert parking_error(p) is None,(arm,parking_error(p))
area.release(owner['run'],owner['agent'],owner['arm'])
print(json.dumps({'before':before,'after':area.snapshot()['sorting-table']}))
'''
d=json.loads(run(code,timeout=100));(OUT/'shared-area-release.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
