"""Compare a bound private Base's schema with the local dictionary. No record API calls."""
import argparse
import os
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit


def check_request(cmd):
    # Only the three metadata queries required to compare a schema.
    if len(cmd)==5 and cmd[:4]==('wiki','spaces','get_node','--token'):
        ids=cmd[4:]
    elif len(cmd)==4 and cmd[:3]==('base','+table-list','--base-token'):
        ids=cmd[3:]
    elif len(cmd)==6 and cmd[:3]==('base','+field-list','--base-token') and cmd[4]=='--table-id':
        ids=(cmd[3],cmd[5])
    else:
        raise ValueError('表结构检查只允许读取知识库节点、表和字段。')
    if not all(isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_-]*', x) for x in ids):
        raise ValueError('节点、表或文档标识不合法。')


def get(cli,profile,*cmd):
    check_request(cmd)
    args=[cli]+(['--profile',profile] if profile else [])+list(cmd)+['--as','user','--json']
    result=subprocess.run(args,capture_output=True,timeout=35)
    try:
        obj=json.loads(result.stdout or result.stderr)
    except ValueError:
        raise ValueError('飞书 CLI 未返回可用结果，请检查配置、登录和最小权限。') from None
    if result.returncode or not isinstance(obj,dict) or obj.get('ok') is False or obj.get('code',0)!=0:
        err=obj.get('error',{}) if isinstance(obj,dict) else {}
        code=err.get('subtype','') if isinstance(err,dict) else ''
        label=code if re.fullmatch(r'[a-z_]{1,44}',str(code)) else 'request_failed'
        raise ValueError('命令 '+cmd[1]+' 未成功，检查应用、身份与权限。'+str(label))
    return obj.get('data',obj)


def collection(value,key):
    if isinstance(value,list):
        return value
    if isinstance(value,dict):
        for k in [key,'items','list']:
            if isinstance(value.get(k),list):
                return value[k]
    raise ValueError('无法识别 '+key+' 元数据，未继续。')


def native_issues(title,meta,conf,definitions,layout,options):
    byname={it['name']:it for it in meta}
    errors=[]
    names=set(definitions[title]['columns'])
    def check_link(name,ref,reverse):
        names.add(name)
        col=byname.get(name,{})
        if col.get('type')!='link' or col.get('link_table')!=conf['tableIds'][ref] or bool(col.get('bidirectional'))!=reverse:
            errors.append(name)
    for k in definitions[title]['columns']:
        if byname.get(k,{}).get('type')!='text': errors.append(k)
        if k in options:
            name=k+layout['select_suffix']
            names.add(name)
            col=byname.get(name,{})
            if col.get('type')!='select' or col.get('multiple') or [v['name'] for v in col.get('options',[])]!=options[k]:
                errors.append(name)
    for key,target in definitions[title]['links'].items():
        check_link(key+layout['link_suffix'],target,key in layout['reverse'].get(title,{}))
    for owner,links in layout['reverse'].items():
        for key,reverse in links.items():
            if definitions[owner]['links'][key]==title:
                check_link(reverse+layout['link_suffix'],owner,True)
    return {'表':title,'所需字段数':len(names),'缺少字段':sorted(names-set(byname)),
            '额外字段数':len(set(byname)-names),'结构异常':errors,
            '文本':sum(col.get('type')=='text' for col in meta),
            '关联':sum(col.get('type')=='link' for col in meta),
            '单选':sum(col.get('type')=='select' for col in meta)}


def audit(conf,call,definitions,schema=None):
    layout=conf.get('layout','text')
    if layout not in ('text','linked-v1') or (layout=='linked-v1' and not schema):
        raise ValueError('请核对绑定的表结构版本。')
    def parts(x):
        u=urlsplit(x)
        if u.scheme!='https' or not u.hostname or not u.hostname.endswith('.feishu.cn') or not re.fullmatch('/wiki/[a-zA-Z0-9]+',u.path):
            raise ValueError('请使用已核对的飞书知识库节点链接。')
        return u.hostname,u.path.split('/')[-1]
    host,doc=parts(conf['wiki'])
    second,table=parts(conf['base'])
    if host!=second or doc==table:
        raise ValueError('首页与多维表格节点不匹配。')
    def node(key):
        response=call('wiki','spaces','get_node','--token',key)
        data=response.get('node',response)
        if data.get('node_token',key)!=key:
            raise ValueError('节点与本地指定位置不一致，已停止。')
        return data
    root=node(doc)
    base=node(table)
    if not root.get('space_id') or base.get('space_id')!=root.get('space_id') or base.get('obj_type')!='bitable':
        raise ValueError('未确认两个节点属于同一知识库，已停止。')
    if conf.get('spaceId') and str(root['space_id'])!=str(conf['spaceId']):
        raise ValueError('知识库与本地绑定位置不一致，已停止。')
    token=base['obj_token']
    items=collection(call('base','+table-list','--base-token',token),'tables')
    ids={t.get('name',t.get('table_name')):t.get('id',t.get('table_id')) for t in items}
    results=[]
    for title,definition in definitions.items():
        bound=conf['tableIds'].get(title)
        if not bound or ids.get(title)!=bound:
            results.append({'表':title,'异常':'未找到已绑定的同名表，核对后再操作。'})
            continue
        fields=collection(call('base','+field-list','--base-token',token,'--table-id',bound),'fields')
        if layout=='linked-v1':
            results.append(native_issues(title,fields,conf,definitions,schema['native'],schema['options']))
            continue
        labels=[f.get('name',f.get('field_name')) for f in fields]
        absent=[v for v in definition['columns'] if v not in labels]
        results.append({'表':title,'所需字段数':len(definition['columns']),'缺少字段':absent,'额外字段数':sum(name not in definition['columns'] for name in labels)})
    return results


def main():
    p=argparse.ArgumentParser(description='仅检查已绑定库、表、字段是否匹配，不读取记录。')
    p.add_argument('--location',type=Path,default=Path.home()/'.xylon-study'/'location.json')
    local=Path.home()/'.xylon-study'/'bin'/('lark-cli.exe' if os.name=='nt' else 'lark-cli')
    p.add_argument('--cli',default=str(local) if local.is_file() else shutil.which('lark-cli'))
    p.add_argument('--profile')
    args=p.parse_args()
    if not args.cli:
        p.error('未找到已安装的飞书官方 CLI，请用 --cli 指向已验证的可执行文件。')
    try:
        schema=json.loads((Path(__file__).resolve().parents[1]/'assets/tables.json').read_text(encoding='utf8'))
        info=json.loads(args.location.read_text(encoding='utf-8-sig'))
        profile=args.profile or info.get('profile')
        res=audit(info,lambda *cmd:get(args.cli,profile,*cmd),schema['tables'],schema)
    except (ValueError,KeyError,OSError,TypeError,AttributeError,subprocess.TimeoutExpired) as err:
        p.error(str(err) if isinstance(err,ValueError) else '检查未完成，请核对本地配置和飞书 CLI。')
    print(json.dumps(res,ensure_ascii=False,indent=2))
    return int(any(r.get('异常') or r.get('缺少字段') or r.get('结构异常') for r in res))


if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(encoding='utf8')
    raise SystemExit(main())
