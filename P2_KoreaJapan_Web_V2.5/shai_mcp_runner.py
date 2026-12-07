"""Small process adapter for the existing SHAI client API."""
import asyncio, importlib.util, json, pathlib, sys
if __name__=='__main__':
    client,config,args,action=sys.argv[1:]
    try:
        spec=importlib.util.spec_from_file_location('shai_existing_mcp',client)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        c=json.loads(pathlib.Path(config).read_text(encoding='utf-8'))
        a=json.loads(pathlib.Path(args).read_text(encoding='utf-8'))
        result=asyncio.run(module.run(c,action=action,tool='p2_news_chat' if action=='call' else None,arguments=a if action=='call' else None,timeout=135))
        print(json.dumps(result,ensure_ascii=True))
    except Exception as exc:
        print(json.dumps({'state':'failed','error_type':type(exc).__name__}));sys.exit(1)
