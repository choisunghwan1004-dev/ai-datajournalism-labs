"""P2 tool harness over verified SHAI RC2 authenticated loopback gateway."""
import os,json,urllib.request,urllib.error,urllib.parse
from agent_engine import SYSTEM,tool_specs

def request(messages,tools):
    base=os.environ.get('SHAI_P2_GATEWAY','http://127.0.0.1:8190').rstrip('/')
    p=urllib.parse.urlsplit(base)
    if p.scheme!='http' or p.hostname not in {'127.0.0.1','localhost','::1'} or p.path or p.query or p.fragment or p.username or p.password:raise ValueError('SHAI local gateway required')
    token=os.environ.get('REA_ENGINE_TOKEN','')
    if len(token)<24:raise ValueError('REA_ENGINE_TOKEN not configured')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):raise ValueError('gateway redirect blocked')
    req=urllib.request.Request(base+'/api/engine',data=json.dumps({'action':'p2_news_chat','messages':messages,'tools':tools},ensure_ascii=False).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+token})
    with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=135) as r:
        raw=r.read(1000001)
    if len(raw)>1000000:raise ValueError('response too large')
    return json.loads(raw)

def run(harness,question,prior='',transport=None):
    if transport is None:
        mode=os.environ.get('SHAI_P2_TRANSPORT','mcp')
        if mode=='mcp':
            from shai_mcp_transport import request as transport
        elif mode=='http':transport=request
        else:raise ValueError('Unsupported SHAI transport')
    messages=[{'role':'system','content':SYSTEM},{'role':'user','content':('직전 질문: '+prior+'\n' if prior else '')+question}]
    tools=[{'type':'function','function':{k:v for k,v in t.items() if k in ('name','description','parameters')}} for t in tool_specs()]
    trace=[]
    for i in range(5):
        try:
            response=transport(messages,tools); msg=response['message']; calls=msg.get('tool_calls') or []
            if not isinstance(calls,list) or len(calls)>1:raise ValueError('one tool call per turn')
            if not calls:
                found=any(isinstance(x['result'],dict) and x['result'].get('status')=='EVIDENCE_FOUND' for x in trace)
                answer=msg.get('content','')
                return harness.result('SHAI_DRAFT' if found and isinstance(answer,str) and answer.strip() else 'SHAI_HELD',answer if found and isinstance(answer,str) and answer.strip() else '확인 불가: 근거 또는 답변 부족',trace)
            fn=calls[0]['function']; name=fn['name']; args=fn['arguments']
            if isinstance(args,str):args=json.loads(args)
            result=harness.execute(name,args)
            trace.append({'tool':name,'input':args,'result':result});messages.append(msg);messages.append({'role':'tool','tool_name':name,'content':json.dumps(result,ensure_ascii=False)})
        except Exception as exc:
            trace.append({'tool':'SHAI','input':{},'result':{'error_type':type(exc).__name__}})
            return harness.result('SHAI_ERROR','SHAI 연결 또는 도구 실행 실패. 로컬 엔진·인증·모델 설정을 확인하고 실제 자료 조회 모드를 이용하세요.',trace)
    return harness.result('SHAI_HELD','확인 불가: 최대 5회 호출. 사람 검토 필요.',trace)
