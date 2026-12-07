"""Use installed SHAI RC2 MCP client; no private engine bundled."""
import os, json, pathlib, subprocess, sys, tempfile
TOOL='p2_news_chat'
def call(action='call', messages=None, tools=None):
    engine=pathlib.Path(os.environ.get('SHAI_ENGINE_DIR','')).expanduser()
    workspace=pathlib.Path(os.environ.get('SHAI_WORKSPACE','')).expanduser()
    if not os.environ.get('SHAI_ENGINE_DIR') or not os.environ.get('SHAI_WORKSPACE') or not workspace.is_dir():
        raise ValueError('SHAI_ENGINE_DIR / SHAI_WORKSPACE required')
    engine=engine.resolve(); workspace=workspace.resolve()
    client=engine/'mcp_connection.py'; server=engine/'mcp_server.py'
    if not client.is_file() or not server.is_file():raise ValueError('SHAI MCP source missing')
    python=pathlib.Path(os.environ.get('SHAI_PYTHON',sys.executable)).resolve()
    if not python.is_file():raise ValueError('SHAI Python missing')
    config={'transport':'stdio','command':str(python),'args':[str(server),'--workspace',str(workspace)]}
    # Send messages via protected temporary file, not command-line argument.
    with tempfile.TemporaryDirectory(prefix='p2-mcp-') as td:
        p=pathlib.Path(td)/'config.json'; p.write_text(json.dumps(config),encoding='utf-8')
        a=pathlib.Path(td)/'args.json'; a.write_text(json.dumps({'messages':messages,'tools':tools},ensure_ascii=False),encoding='utf-8')
        runner=pathlib.Path(__file__).with_name('shai_mcp_runner.py')
        proc=subprocess.run([str(python),str(runner),str(client),str(p),str(a),action],capture_output=True,text=True,encoding='utf-8',timeout=150,cwd=str(engine))
    if proc.returncode:raise RuntimeError('SHAI MCP client failed')
    result=json.loads(proc.stdout)
    if action=='list':
        if result.get('state')!='connected':raise RuntimeError('MCP not connected')
        value=result['result']; items=value.get('tools',[]) if isinstance(value,dict) else value
        if not any(isinstance(t,dict) and t.get('name')==TOOL for t in items):raise RuntimeError('P2 MCP tool missing')
        return {'state':'connected','tool':TOOL}
    if result.get('state')!='completed':raise RuntimeError('MCP tool error')
    value=result['result']
    if not isinstance(value,dict):raise ValueError('Invalid MCP result')
    if isinstance(value.get('structuredContent'),dict):value=value['structuredContent']
    elif isinstance(value.get('structured_content'),dict):value=value['structured_content']
    elif 'content' in value:
        blocks=value['content']; value=json.loads(blocks[0]['text']) if len(blocks)==1 and blocks[0].get('type')=='text' else {}
    if not isinstance(value.get('message'),dict):raise ValueError('Missing model message')
    return value

def request(messages,tools):return call('call',messages,tools)
