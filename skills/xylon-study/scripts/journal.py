"""Search or append a single local record. Offline. No uploads or edits in place."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import sys
from uuid import uuid4

SKILL = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((SKILL / 'assets/tables.json').read_text('utf8'))
TABLES = SCHEMA['tables']
CODE = r'[A-Z]-[A-Z0-9][A-Z0-9_-]{0,55}'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def fields(obj):
    if not isinstance(obj, dict) or not isinstance(obj.get('表'), str) or obj['表'] not in TABLES:
        raise ValueError('记录需指定“表”，表名见 tables.json。')
    spec = TABLES[obj['表']]
    if set(obj).difference(spec['columns'], ['表']):
        raise ValueError('有未知字段，请核对字段字典。')
    if not all(isinstance(v, str) for v in obj.values()):
        raise ValueError('每项用文本，多条关联用英文逗号。')
    if any(not obj.get(k, '').strip() for k in spec['required']):
        raise ValueError('缺少必要字段，请按表核对。')
    if not re.fullmatch(CODE, obj['编号']) or obj['编号'][0] != spec['prefix']:
        raise ValueError('编号格式或前缀错误。')
    if date.fromisoformat(obj['记录日期']).isoformat() != obj['记录日期']:
        raise ValueError('记录日期用 YYYY-MM-DD。')
    for k, vals in SCHEMA['options'].items():
        if obj.get(k) and obj[k] not in vals:
            raise ValueError(k+' 的取值不符。')
    if obj['表'] == '决策':
        if obj['阶段'] == '比较中' and obj.get('本人选择', '').strip():
            raise ValueError('尚在比较，不能代填本人选择。')
        if obj['阶段'] in ('已决定','已执行') and not obj.get('本人选择','').strip():
            raise ValueError('已决定或已执行时需有本人选择。')
    if obj['表'] == '复盘' and not any(obj.get(k,'').strip() for k in ('原决定','原经历','上次复盘')):
        raise ValueError('复盘需关联一个原决定、经历或上次复盘。')
    return spec


def lookup(folder, code):
    if not re.fullmatch(CODE, code):
        raise ValueError('无效编号。')
    path = folder / (code + '.json')
    if path.is_symlink() or not path.is_file():
        raise ValueError('找不到本地记录 '+code)
    obj = read(path)
    fields(obj)
    if obj['编号'] != code:
        raise ValueError('文件名与编号不同。')
    return obj


def append(folder, obj, commit=False, confirmed=False):
    spec = fields(obj)
    key = obj['编号']
    path = folder / (key + '.json')
    if path.exists() or path.is_symlink():
        raise ValueError('编号已存在，拒绝覆盖。查原文或另写后续记录。')
    for name, target in spec['links'].items():
        if not obj.get(name,'').strip():
            continue
        for link in obj[name].split(','):
            if lookup(folder,link.strip())['表'] != target:
                raise ValueError(name+' 的关联表错误。')
    if not commit:
        return '预览通过，未保存。'+obj['表']+' '+key
    if obj['审核'] != '待审核' and not confirmed:
        raise ValueError('确认或撤回须有用户的明确依据，并由调用方传 --confirmed。')
    payload = json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    temp = folder/('.pending-'+uuid4().hex)
    try:
        with os.fdopen(os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf8') as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        # Atomic no-replace publication on NTFS and other hard-link capable volumes.
        os.link(temp, path)
    finally:
        if temp.is_file():
            temp.unlink()
    if lookup(folder,key) != obj:
        raise ValueError('读回内容不一致。请先核对，不要重复写入。')
    return '已存本地并核对 '+key+'。未上传。'


def main():
    cli = argparse.ArgumentParser(description='离线单条记录。只用指定的私人目录。')
    cli.add_argument('folder',type=Path)
    cmds = cli.add_subparsers(dest='cmd',required=True)
    p = cmds.add_parser('add')
    p.add_argument('input',help='输入 JSON 文件或 - 表示标准输入')
    p.add_argument('--commit',action='store_true')
    p.add_argument('--confirmed',action='store_true')
    p = cmds.add_parser('show')
    p.add_argument('code')
    p = cmds.add_parser('find')
    p.add_argument('term')
    p.add_argument('--table',choices=list(TABLES))
    p.add_argument('--limit',type=int,default=10,choices=range(1,51),metavar='1..50')
    args = cli.parse_args()
    try:
        folder = args.folder.resolve()
        if folder == SKILL or SKILL in folder.parents or folder.parent == folder:
            raise ValueError('必须指定技能目录以外的私人子目录。')
        if args.cmd=='add':
            obj = json.loads(sys.stdin.buffer.read().decode('utf-8-sig')) if args.input=='-' else read(Path(args.input))
            print(append(folder,obj,args.commit,args.confirmed))
        elif args.cmd=='show':
            print(json.dumps(lookup(folder,args.code),ensure_ascii=False,indent=2))
        else:
            if not args.term.strip() or not folder.is_dir():
                raise ValueError('请提供已有的目录和非空检索词。')
            prefix=TABLES[args.table]['prefix'] if args.table else '[A-Z]'
            matches=[]
            for path in folder.glob(prefix+'-*.json'):
                if not re.fullmatch(CODE,path.stem):
                    continue
                rec=lookup(folder,path.stem)
                if args.term.casefold() in '\n'.join(rec.values()).casefold():
                    matches.append([rec[k] for k in ('记录日期','表','编号','审核','标题')])
            print(json.dumps(sorted(matches,reverse=True)[:args.limit],ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError) as err:
        cli.error(str(err))


if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(encoding='utf8')
    main()
