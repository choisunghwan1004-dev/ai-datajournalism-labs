import sys,json
from shai_mcp_transport import call
try:
    print(json.dumps(call('list'),ensure_ascii=False));sys.exit(0)
except Exception as e:
    print('MCP NOT VERIFIED:',type(e).__name__,str(e));sys.exit(1)
