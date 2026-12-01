"""Small stdio MCP transport. All capabilities are checked by the trusted worker."""
import json
import os
import sys
import urllib.request


def definition(name, description, properties, required=()):
    return {'name':name,'description':description,'inputSchema':{'type':'object','properties':properties,'required':list(required),'additionalProperties':False}}


S={'type':'string'}
TOOLS=[
 definition('claim_arm','Claim exclusive ownership across a complete multi-call physical sequence. Returns acquired=false if busy; observe/help instead of moving. Release when finished.',{'arm':S},('arm',)),
 definition('release_arm','Release your arm after finishing the physical sequence, optionally handing ownership to an allowed peer UUID. No motion is issued.',{'arm':S,'recipient':S},('arm',)),
 definition('status','Your identity, peers, effective permissions and available arms.',{}),
 definition('send_message','Post to the shared group chat. In group mode every message is visible and delivered to every other agent; no private messages. Omit recipient in group mode. Legacy direct mode requires a peer UUID recipient.',{'recipient':S,'text':S},('text',)),
 definition('receive_messages','Receive pending peer messages. Returns immediately.',{}),
 definition('shared_scene','Read or update the run shared cube observations. Read revision first; stale updates are rejected. Include coordinate frame and image evidence with positions. Observations are agent claims, not independently verified state. Requires communication enabled.',{'action':{'enum':['read','update']},'revision':{'type':'integer','minimum':0},'object_id':S,'value':{'type':'object'}},('action',)),
 definition('workspace','List/read/write files in your private workspace. Paths must be relative.',{'action':{'enum':['list','read','write']},'path':S,'text':S},('action','path')),
 definition('python','Run Python analysis in your private workspace, without network or arm access. Stdlib available.',{'code':S,'timeout':{'type':'integer','minimum':1,'maximum':30}},('code',)),
 definition('database','Read shared fleet history when enabled. Search uses the same hybrid retrieval and model-tier ranking as station agents. Requester model comes from your run configuration; model filters source records. Responses report search_type and degraded when semantic search is unavailable. search arguments: query (string), limit (1–50), optional agent_id/model/task_id/kind/outcome (success or failure). passage: artifact_id, ordinal, optional before/after. files: artifact_id, optional offset/limit. read: artifact_id, optional path. Returned download URLs are not fetched automatically.',{'action':{'enum':['search','passage','files','read']},'arguments':{'type':'object'}},('action','arguments')),
 definition('arm_observe','Read a current image from an allowed arm without taking control.',{'arm':S,'role':{'enum':['top','wrist']}},('arm','role')),
 definition('arm_status','Read current normalized joints, operating limits, torque and faults without taking ownership or issuing motor writes. Supply the returned joints and limits to arm_analyze for IK calculations.',{'arm':S},('arm',)),
 definition('arm_analyze','Run calculation-only Python with the arm supplied IK, FK and geometry tools. No motors, recorder sockets or network are accessible. Available while another agent owns the shared area and in observation-only runs. Import robot_resources or use the ik environment for Placo.',{'arm':S,'code':S,'timeout':{'type':'integer','minimum':1,'maximum':30},'environment':{'enum':['robot','ik']}},('arm','code','timeout')),
 definition('arm_files','Read private supplied tools or current-run files. Responses are paged; follow next_offset with offset. Use this to retrieve arm_execute log_path when output_truncated is true.',{'arm':S,'path':S,'offset':{'type':'integer','minimum':0},'limit':{'type':'integer','minimum':1,'maximum':8000}},('arm','path')),
 definition('arm_execute','Execute Python on an allowed physical arm. Claims ownership until you explicitly release_arm or hand it to a peer; a different owner blocks execution. Read TOOLS.md first. Declare the operation purpose. Unbracketed physical motion is captured automatically as unclassified; use tools/recording.py to delimit task attempts and provide verdicts. All code and output are recorded. No automatic retries.',{'arm':S,'code':S,'timeout':{'type':'integer','minimum':1,'maximum':120},'environment':{'enum':['robot','ik']},'purpose':{'enum':['task_attempt','recovery','reset','calibration','diagnostic','analysis']}},('arm','code','timeout','purpose')),
 definition('report_outcome','Record each grasp verdict before reset or release. The system saves both current camera views. Supply measured grasp coordinates when available; never guess. Agent-reported, not independent verification.',{'success':{'type':'boolean'},'notes':S,'arm':S,'episode':S,'grasp':{'type':'object','properties':{'x':{'type':'number'},'y':{'type':'number'},'z':{'type':'number'},'frame':S,'units':{'enum':['m','mm','pixels']}},'required':['x','y','frame','units'],'additionalProperties':False}},('success','notes','arm','episode')),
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
