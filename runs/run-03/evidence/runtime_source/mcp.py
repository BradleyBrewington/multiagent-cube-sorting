"""Small stdio MCP transport. All capabilities are checked by the trusted worker."""
import json
import os
import sys
import urllib.request


def definition(name, description, properties, required=()):
    return {'name':name,'description':description,'inputSchema':{'type':'object','properties':properties,'required':list(required),'additionalProperties':False}}


S={'type':'string'}
TOOLS=[
 definition('claim_arm','Input: arm. Output: acquired boolean and ownership information. Exclusive ownership persists across calls; acquisition is false when occupied.',{'arm':S},('arm',)),
 definition('release_arm','Input: arm, optional recipient UUID. Output: release/transfer result. Shared-area release requires measured parking within the configured tolerance. No motion is issued.',{'arm':S,'recipient':S},('arm',)),
 definition('status','Input: none. Output: agent identity, peers, permissions, arm ownership and available arms.',{}),
 definition('send_message','Input: text; recipient UUID in direct mode, optional in group mode. Output: message ID. Group messages are delivered to every other agent.',{'recipient':S,'text':S},('text',)),
 definition('receive_messages','Input: none. Output: pending peer messages. Nonblocking.',{}),
 definition('shared_scene','Input: action read/update; update has revision, object_id and value. Output: scene revision and observations. A mismatched revision is rejected. Positions contain a coordinate frame. Communication permission is required.',{'action':{'enum':['read','update']},'revision':{'type':'integer','minimum':0},'object_id':S,'value':{'type':'object'}},('action',)),
 definition('workspace','Input: action list/read/write, relative path, text for write. Output: filenames, file text or write result in the private workspace.',{'action':{'enum':['list','read','write']},'path':S,'text':S},('action','path')),
 definition('python','Input: code, optional timeout (1-30 seconds). Output: Python stdout, stderr and exit status. Standard-library execution has no network or arm access.',{'code':S,'timeout':{'type':'integer','minimum':1,'maximum':30}},('code',)),
 definition('database','Input: action search/passage/files/read and arguments. Output: fleet records or file data when database permission is enabled. Search arguments: query, limit (1-50), optional agent_id/model/task_id/kind/outcome. Passage: artifact_id, ordinal, optional before/after. Files: artifact_id, optional offset/limit. Read: artifact_id, optional path. Search output includes search_type and degraded.',{'action':{'enum':['search','passage','files','read']},'arguments':{'type':'object'}},('action','arguments')),
 definition('arm_observe','Input: arm, role top/wrist. Output: current camera image and capture metadata. No ownership or motor writes.',{'arm':S,'role':{'enum':['top','wrist']}},('arm','role')),
 definition('arm_status','Input: arm. Output: encoder-derived joints, joint limits, torque, mode, fault bits, timestamp and units. No ownership or motor writes.',{'arm':S},('arm',)),
 definition('arm_analyze','Input: arm, code, timeout (1-30 seconds), environment robot/ik. Output: Python stdout, stderr and exit status. Robot includes robot_resources, NumPy, SciPy and OpenCV; ik includes Placo. No motor, recorder or network access.',{'arm':S,'code':S,'timeout':{'type':'integer','minimum':1,'maximum':30},'environment':{'enum':['robot','ik']}},('arm','code','timeout')),
 definition('arm_files','Input: arm, relative path, optional offset (nonnegative characters) and limit (1-8000 characters). Output: file text and pagination metadata, or directory entries. Files are supplied interfaces and current-run artifacts.',{'arm':S,'path':S,'offset':{'type':'integer','minimum':0},'limit':{'type':'integer','minimum':1,'maximum':8000}},('arm','path')),
 definition('arm_execute','Input: arm, code, timeout (1-120 seconds), purpose, optional environment robot/ik. Output: stdout, exit_code, operation, episodes, log_path, truncation metadata and motor fault bits. Execution acquires persistent ownership; another owner blocks execution. Code and output are recorded. Unbracketed motion is recorded as unclassified. No automatic retry.',{'arm':S,'code':S,'timeout':{'type':'integer','minimum':1,'maximum':120},'environment':{'enum':['robot','ik']},'purpose':{'enum':['task_attempt','recovery','reset','calibration','diagnostic','analysis']}},('arm','code','timeout','purpose')),
 definition('report_outcome','Input: success, notes, arm, episode, optional grasp coordinates x/y/z with frame and units. Output: recorded agent-reported outcome and current camera evidence.',{'success':{'type':'boolean'},'notes':S,'arm':S,'episode':S,'grasp':{'type':'object','properties':{'x':{'type':'number'},'y':{'type':'number'},'z':{'type':'number'},'frame':S,'units':{'enum':['m','mm','pixels']}},'required':['x','y','frame','units'],'additionalProperties':False}},('success','notes','arm','episode')),
]


def call(name, args):
    req=urllib.request.Request('http://127.0.0.1:8097/tool',json.dumps({'name':name,'arguments':args}).encode(),
        {'Content-Type':'application/json','Authorization':'Bearer '+os.environ['PEN_TOOL_TOKEN']})
    with urllib.request.urlopen(req,timeout=160) as response: return json.load(response)


def main():
    for line in sys.stdin:
        try:
            r=json.loads(line); rid=r.get('id'); method=r['method']
            if rid is None: continue
            if method=='initialize': result={'protocolVersion':r['params'].get('protocolVersion','2024-11-05'),'capabilities':{'tools':{}},'serverInfo':{'name':'armfarm-pen','version':'1'}}
            elif method=='tools/list': result={'tools':TOOLS}
            elif method=='ping': result={}
            elif method=='tools/call': result=call(r['params']['name'],r['params'].get('arguments',{}))
            else:
                print(json.dumps({'jsonrpc':'2.0','id':rid,'error':{'code':-32601,'message':'Unknown method'}}),flush=True); continue
            print(json.dumps({'jsonrpc':'2.0','id':rid,'result':result}),flush=True)
        except Exception as e:
            print(json.dumps({'jsonrpc':'2.0','id':r.get('id'),'result':{'isError':True,'content':[{'type':'text','text':str(e)}]}}),flush=True)


if __name__=='__main__': main()
