"""SCUT replay import. No network, cookie access or browser profile reads."""
import argparse, collections, html, itertools, json, math, re, shutil, tempfile, zipfile
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import subtitle

SITES = ('video.jw.scut.edu.cn','video-jw-443.webvpn.scut.edu.cn')
REPORT = '字幕导出结果.json'

def digits(x):
    if not re.fullmatch('[0-9]+',str(x)): raise ValueError('编号须为纯数字')
    return str(x)

def safe(s):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', '_',str(s)).strip(' .')[:72] or '课程'

def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def page(path, key, value):
    raw=path.read_text(encoding='utf-8-sig').strip()
    if raw.startswith('<'):
        source=re.search(r'saved from url=\(\d+\)(https://\S+)',raw[:450])
        if source:
            u=urlparse(html.unescape(source[1]))
            if u.hostname not in SITES or parse_qs(u.query).get(key)!=[value]:
                raise ValueError('页面来源或编号不匹配')
        body=re.search(r'<body\b[^>]*>(.*?)</body>',raw,re.S|re.I)
        if not body: raise ValueError('缺少网页正文，请核对登录状态')
        raw=html.unescape(re.sub(r'<[^>]+>','',body[1])).strip()
    return json.loads(raw)

def catalogue(folder,cid):
    files=[folder/(f'catalog{cid}.'+x) for x in ('json','htm','html')]
    path=next((p for p in files if p.is_file()),None)
    if not path: raise ValueError('缺少 catalog'+cid+'.htm 或 .json')
    obj=page(path,'course_id',cid)
    rows=obj.get('result',{}).get('data')
    if not isinstance(rows,list) or not rows: raise ValueError('目录为空或登录失效')
    seen=set()
    for x in rows:
        sid=digits(x['sub_id'])
        if digits(x['course_id'])!=cid: raise ValueError('混入其他课程')
        if sid in seen: continue
        seen.add(sid)
        yield dict(sub_id=sid,title=x.get('title') or sid,teacher=x.get('lecturer_name') or '',
                   status='pending' if str(x['status'])=='6' else 'excluded', platform_status=str(x['status']))

def edge_data(folder,sid):
    path=next((folder/(sid+ext) for ext in ('.json','.htm','.html') if (folder/(sid+ext)).is_file()),None)
    if not path: raise ValueError('缺少该回放的响应文件')
    obj=page(path,'sub_id',sid)
    if not isinstance(obj,dict): raise ValueError('需保存包含回放编号的完整响应')
    if not obj.get('list'):
        if '未查询到语音数据' in str(obj.get('msg')): return []
        raise ValueError('未获得有效数据，核对登录、权限及网页提示')
    if len(obj['list'])!=1 or str(obj['list'][0]['sub_id'])!=sid: raise ValueError('响应回放编号或条数异常')
    raw=obj['list'][0]['all_content']
    return json.loads(raw) if isinstance(raw,str) else raw

def tracks(a):
    pos=[0]+[i+1 for i,(x,y) in enumerate(zip(a,a[1:])) if y['BeginSec']<x['BeginSec']]+[len(a)]
    return [a[b:e] for b,e in zip(pos,pos[1:])]

def similar(a,b):
    # Match content as well as coverage; a reset alone may be a second period.
    def grams(t):
        s=re.sub(r'[\W_]+','',''.join(x['Text'] for x in t)).lower()
        return {s[i:i+4] for i in range(len(s)-3)}
    g,h=grams(a),grams(b)
    return (min(len(g),len(h))>80 and len(g&h)/min(len(g),len(h))>.28
            and a[0]['BeginSec']<=b[0]['BeginSec']+15 and a[-1]['EndSec']>=b[-1]['EndSec']-15
            and sum(len(x['Text']) for x in a)>=.85*sum(len(x['Text']) for x in b))

def process(raw,entry,choice):
    items=subtitle.extract_subtitle_items(raw)
    if not items: raise ValueError('找不到字幕字段')
    a=[]
    for x in items:
        if not isinstance(x.get('Text'),str) or not x['Text'].strip(): continue
        b=float(x['BeginSec']); e=float(x.get('EndSec',b+5))
        if not 0<=b<=e or not math.isfinite(e): raise ValueError('时间戳异常')
        a.append(dict(x,BeginSec=b,EndSec=e))
    if not a: raise ValueError('只有空白字幕')
    ts=tracks(a)
    entry.update(tracks=[dict(count=len(t),start=t[0]['BeginSec'],end=t[-1]['EndSec']) for t in ts])
    if choice is None:
        if len(ts)>1 and not all(similar(ts[0],t) for t in ts[1:]):
            raise ValueError('时间重置且无法确认重复，请检查原始备份后指定轨道或分段处理')
        choice=1
    if not 1<=choice<=len(ts): raise ValueError('所选轨道不存在')
    a=ts[choice-1]
    groups=[list(g) for _,g in itertools.groupby(a,key=lambda x:x['BeginSec'])]
    changed=0
    for j,g in enumerate(groups):
        b=g[0]['BeginSec']; e=max(x['EndSec'] for x in g)
        if e==b: e=b+1
        if j+1<len(groups): e=min(e,groups[j+1][0]['BeginSec'])
        if (e-b)*1000<len(g): raise ValueError('时间精度不足')
        for i,x in enumerate(g):
            pair=(round(b+(e-b)*i/len(g),3),round(b+(e-b)*(i+1)/len(g),3))
            changed+=pair!=(x['BeginSec'],x['EndSec'])
            x['BeginSec'],x['EndSec']=pair
    chars=sum(len(x['Text'].strip()) for x in a)
    duration=a[-1]['EndSec']-a[0]['BeginSec']
    entry.update(track=choice,adjusted=changed,count=len(a),chars=chars,start=a[0]['BeginSec'],end=a[-1]['EndSec'],
                 review=chars<300 or chars<duration*.4 or len(ts)>1)
    return a

def verify(folder,v):
    name=v['file']
    if re.search(r'[\\/:*?"<>|\x00-\x1f]',name): raise ValueError('文件名错误')
    a=read(folder/(name+'.json'))
    txt=(folder/(name+'.txt')).read_text(encoding='utf8')
    srt=(folder/(name+'.srt')).read_text(encoding='utf8')
    if len(a)!=v['count'] or txt!=subtitle.json_to_text(a) or srt!=subtitle.json_to_srt(a):
        raise ValueError('三种格式不一致')
    t=re.findall(r'(?m)^(\d{2,}:\d\d:\d\d,\d{3}) --> (\d{2,}:\d\d:\d\d,\d{3})$',srt)
    if len(t)!=len(a) or any(b>=e for b,e in t) or any(i[1]>j[0] for i,j in zip(t,t[1:])):
        raise ValueError('SRT 时间轴异常')
    return a

def publish(stage,out):
    out.mkdir(parents=True,exist_ok=True)
    for f in stage.iterdir():
        if (out/f.name).exists(): raise FileExistsError('请使用新的批次目录，已存在 '+str(out/f.name))
    for f in stage.iterdir():
        with f.open('rb') as src,(out/f.name).open('xb') as dst: shutil.copyfileobj(src,dst)

def run(args,stage):
    cid=digits(args.cid);src=args.src
    choices={digits(s):int(n) for s,n in (x.split('=') for x in args.track)}
    report=dict(course_id=cid,course_title=args.title,site=args.site,tenant=digits(args.tenant))
    if src.is_dir():
        rows=list(catalogue(src,cid))
        def load(sid): return edge_data(src,sid)
    else:
        with zipfile.ZipFile(src) as z:
            if sum(p.file_size for p in z.infolist())>500_000_000: raise ValueError('请检查压缩包大小')
            obj=json.loads(z.read(REPORT).decode('utf-8-sig'))
            if digits(obj['course_id'])!=cid: raise ValueError('压缩包课程号不符')
            rows=[{k:x.get(k,'') for k in ('title','sub_id','status','teacher','reason')} for x in obj['results']]
            report['excluded']=obj.get('excluded',{})
            names=z.namelist()
        def load(sid):
            hits=[n for n in names if n.endswith('_'+sid+'.json')]
            if len(hits)!=1: raise ValueError('缺少唯一的 JSON，请勾选 JSON 重新导出')
            with zipfile.ZipFile(src) as z: return json.loads(z.read(hits[0]).decode('utf-8-sig'))
    if args.only:
        wanted={digits(x) for x in args.only}
        rows=[x for x in rows if str(x['sub_id']) in wanted]
        if len(rows)!=len(wanted): raise ValueError('选定课次与目录不一致')
    if args.extra:
        # Rows visible in the course UI but omitted from the catalogue.
        report['ui_excluded']=read(args.extra)
    if not rows or len({digits(x['sub_id']) for x in rows})!=len(rows): raise ValueError('无课次或编号重复')
    n=0
    with zipfile.ZipFile(stage/'平台原始字幕备份.zip','x',zipfile.ZIP_DEFLATED) as backup:
        for v in rows:
            sid=v['sub_id']=digits(v['sub_id'])
            if v['status']=='excluded': continue
            n+=1
            if v['status'] not in ('pending','exported'): continue
            try:
                raw=load(sid)
                if raw==[]:
                    v.update(status='no_subtitle',reason='未查询到语音数据');continue
                backup.writestr(sid+'.json',dump(raw))
                a=process(raw,v,choices.get(sid))
                name=f"{n:02}_{safe(v['title'])}_{sid}"
                v.update(status='exported',file=name)
                for ext,body in [('json',dump(a)),('txt',subtitle.json_to_text(a)),('srt',subtitle.json_to_srt(a))]:
                    (stage/(name+'.'+ext)).write_text(body,encoding='utf8')
                verify(stage,v)
            except (ValueError,KeyError,TypeError,IndexError,AttributeError) as exc:
                v.update(status='error',reason=str(exc)[:150])
                print(sid,'需检查',v['reason'])
                if 'file' in v:
                    for ext in ('.json','.srt','.txt'): (stage/(v['file']+ext)).unlink(missing_ok=True)
                    del v['file']
    report['results']=rows
    report['counts']=dict(collections.Counter(x['status'] for x in rows))
    (stage/REPORT).write_text(dump(report),encoding='utf8')
    with zipfile.ZipFile(stage/'平台原始字幕备份.zip') as z:
        if z.testzip(): raise ValueError('原始备份损坏')
    publish(stage,args.out)
    print(report['counts'],'复核', [x['sub_id'] for x in rows if x.get('review')])
    if any(x['status'] not in ('exported','excluded','no_subtitle') for x in rows): raise SystemExit(2)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path);p.add_argument('cid')
    p.add_argument('--site',choices=SITES,default=SITES[0]);p.add_argument('--tenant',default='21')
    p.add_argument('--plan',action='store_true');p.add_argument('--title');p.add_argument('--out',type=Path)
    p.add_argument('--track',action='append',default=[]);p.add_argument('--only',action='append');p.add_argument('--extra',type=Path)
    args=p.parse_args()
    if args.plan:
        for r in catalogue(args.src,digits(args.cid)):
            if r['status']=='pending' and (not args.only or r['sub_id'] in args.only):
                print(r['title'],r['sub_id']+'.htm','https://'+args.site+'/courseapi/v3/web-socket/search-trans-result?sub_id='+r['sub_id']+'&format=json')
    else:
        if not args.title or not args.out: p.error('需要 --title 和 --out')
        with tempfile.TemporaryDirectory() as tmp: run(args,Path(tmp))
