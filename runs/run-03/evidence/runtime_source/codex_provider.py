"""Codex app-server adapter with only the trusted Pen tool capabilities.

Credentials are obtained from the existing central broker; rotating credentials
are never copied. No local execution environment is exposed to the model.
"""
import argparse
import json
import os
from pathlib import Path
import queue
import time
import urllib.request

from runner.codex_rpc import RPC
from pens.mcp import TOOLS, call


def emit(value):
    print(json.dumps(value), flush=True)


def previous_usage(path):
    # Provider transcript counters, not task instructions or tool replay.
    with Path(path).open('rb') as stream:
        stream.seek(0,2);end=stream.tell();tail=b''
        while end:
            start=max(0,end-65536);stream.seek(start)
            lines=(stream.read(end-start)+tail).split(b'\n')
            tail=lines.pop(0) if start else b''
            for line in reversed(lines):
                try:value=json.loads(line)
                except ValueError:continue
                payload=value.get('payload',{})
                if payload.get('type')=='token_count' and payload.get('info'):
                    return payload['info'].get('total_token_usage') or {}
            end=start
    return {}


class Access:
    def __init__(self, path, model):
        self.config = json.loads(Path(path).read_text())
        self.model = model
        self.generation = None
        self.account = None
        self.epoch = None

    def fetch(self, rejected=False):
        body = {'model': self.model, 'epoch': self.epoch}
        if rejected:
            body.update(rejected_generation=self.generation, expected_epoch=self.epoch)
        request = urllib.request.Request(self.config['url'], json.dumps(body).encode(),
            {'Content-Type':'application/json', 'X-Agent-ID':self.config['agent_id'],
             'X-Pen-Worker-Token':self.config['token']})
        with urllib.request.urlopen(request, timeout=12) as response:
            value = json.load(response)
        if self.account is not None and value['chatgptAccountId'] != self.account:
            raise RuntimeError('Codex account changed; stop instead of replaying work')
        self.account = value['chatgptAccountId']
        self.generation = value['generation']; self.epoch = value.get('epoch')
        return {key:value[key] for key in ('accessToken','chatgptAccountId','chatgptPlanType')}


def tool_response(result):
    content = []
    for item in result.get('content', []):
        if item['type'] == 'text': content.append({'type':'inputText','text':item['text']})
        elif item['type'] == 'image':
            content.append({'type':'inputImage','imageUrl':'data:'+item['mimeType']+';base64,'+item['data']})
    return {'success':not result.get('isError',False), 'contentItems':content}


def thread_parameters(model, cwd):
    return {'model':model, 'allowProviderModelFallback':False, 'cwd':str(cwd),
            'approvalPolicy':'never', 'sandbox':'read-only', 'environments':[],
            'baseInstructions':'', 'developerInstructions':'',
            'dynamicTools':[dict(tool, type='function') for tool in TOOLS]}


def run(model, effort, prompt, session=None):
    Path(os.environ['CODEX_HOME']).mkdir(mode=0o700,parents=True,exist_ok=True)
    access = Access(os.environ['PEN_CODEX_ACCESS_FILE'], model)
    token = access.fetch()
    names = {tool['name'] for tool in TOOLS}
    def request(method, params):
        if method == 'account/chatgptAuthTokens/refresh': return access.fetch(rejected=True)
        if method == 'item/tool/call':
            if params.get('namespace') or params['tool'] not in names:
                raise PermissionError('Tool is not a Pen capability')
            try: return tool_response(call(params['tool'],params['arguments']))
            except Exception as error:
                # No automatic physical retries, including transport failures.
                return {'success':False,'contentItems':[{'type':'inputText','text':str(error)}]}
        raise PermissionError('Interactive or local execution capability is unavailable')
    args=['/opt/armfarm-auth/bin/codex','app-server','-c','cli_auth_credentials_store="ephemeral"',
          '-c','forced_login_method="chatgpt"']
    rpc=RPC(args,env=dict(os.environ),cwd=Path.cwd(),request=request)
    try:
        rpc.call('account/login/start',{'type':'chatgptAuthTokens',**token});del token
        params=thread_parameters(model,Path.cwd())
        if session:
            # Tools and environment restrictions are persisted with the thread.
            for key in ('dynamicTools','environments','allowProviderModelFallback'): params.pop(key)
            params['threadId']=session
        response=rpc.call('thread/resume' if session else 'thread/start',params)
        thread=response['thread']['id']
        if response.get('model') not in (None,model): raise RuntimeError('Requested model was not selected')
        emit({'type':'system','provider':'codex','session_id':thread,'model':model})
        previous={};path=response['thread'].get('path')
        if session and path:
            previous=previous_usage(path) or {}
        turn=rpc.call('turn/start',{'threadId':thread,'input':[{'type':'text','text':prompt}],
                      'effort':effort,'summary':'concise'})['turn']['id']
        usage=None; last_text=''
        while True:
            try: event=rpc.events.get(timeout=30)
            except queue.Empty:
                if rpc.process.poll() is not None: raise RuntimeError('Codex process stopped')
                continue
            if event is None: raise RuntimeError('Codex process stopped')
            method=event['method'];data=event.get('params',{})
            if method=='error':
                emit({'type':'error','provider':'codex','error':data.get('error',data),
                      'will_retry':data.get('willRetry')})
            if method=='thread/tokenUsage/updated' and data.get('turnId')==turn:
                total=data['tokenUsage']['total']
                usage={dst:max(0,total.get(src,0)-previous.get(dst,0)) for src,dst in
                       [('inputTokens','input_tokens'),('cachedInputTokens','cached_input_tokens'),
                        ('outputTokens','output_tokens'),('reasoningOutputTokens','reasoning_output_tokens')]}
            if method=='item/completed':
                item=data['item']
                if item.get('type')=='agentMessage':
                    last_text=item.get('text','')
                    emit({'type':'assistant','provider':'codex','message':{'content':[{'type':'text','text':last_text}]},'native_item':item})
                else: emit({'type':'codex.item','provider':'codex','item':item})
            if method=='turn/completed' and data['turn']['id']==turn:
                good=data['turn']['status']=='completed'
                emit({'type':'result','provider':'codex','model':model,'session_id':thread,
                      'is_error':not good,'result':last_text if good else str(data['turn'].get('error')),
                      'usage':usage})
                return 0 if good else 1
    finally: rpc.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--model',required=True)
    parser.add_argument('--effort',required=True);parser.add_argument('--session');parser.add_argument('prompt')
    args=parser.parse_args()
    raise SystemExit(run(args.model,args.effort,args.prompt,args.session))
