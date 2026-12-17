"""Prepare timestamped material for review, then typeset grounded notes in Word."""
import argparse, re, tempfile, zipfile
from pathlib import Path
from export import read, dump, digits, safe, REPORT, SITES, verify, publish
from layout import start, para, add, link, anchor, stripe, ink, sea, gold, muted, body, Cm, Document, qn

def tm(t):
    return f'{int(t)//60:02}:{int(t)%60:02}'

def paragraphs(items,fragment,fixes):
    text=''; start_at=last=0
    for x in items:
        t=x['BeginSec']; s=x['Text'].strip()
        if fragment:
            yield t,s
            continue
        if re.fullmatch(r'[嗯啊呃哦唉噢，。！？、 ]+',s): continue
        s=re.sub(r'[嗯呃啊]{3,}','',s)
        for key,value in fixes.items(): s=s.replace(key,value)
        if not s: continue
        if text and (t-last>=16 or len(text)>265 or (len(text)>124 and text[-1] in '。；！？!?' ) or t-start_at>85):
            yield start_at,text
            text=''
        if not text: start_at=t
        elif re.search('[a-zA-Z]$',text) and re.match('[a-zA-Z]',s): text+=' '
        elif t-last>4 and text[-1] not in '，。？！；、': text+='　'
        text+=s
        last=x['EndSec']
    if text: yield start_at,text

def prepare(records,path):
    path.mkdir(parents=True,exist_ok=True)
    template={}
    for v,a in records:
        sid=v['sub_id']
        template[sid]=dict(topic='',first='',second='',tip='',cues='',question='',answer='',fragment=False,fixes={})
        with (path/(sid+'.txt')).open('x',encoding='utf8') as f:
            print(v['title'],v.get('teacher',''),v['count'],v['chars'],'复核' if v['review'] else '',file=f)
            for x in a: print(tm(x['BeginSec']),x['Text'].strip(),file=f)
    with (path/'notes.json').open('x',encoding='utf8') as f: f.write(dump(template))

def gaps(report):
    labels={'5':'无回放','3':'回放生成中','2':'未开始','1':'直播中'}
    for v in report['results']:
        if v['status']=='exported': continue
        why={'no_subtitle':'暂无字幕','excluded':labels.get(v.get('platform_status'),'不可回放')}.get(v['status'],'未成功导出')
        yield str(v['title'])+' · '+why
    exc=report.get('excluded')
    if isinstance(exc,dict):
        for k,t in [('upcoming','未开始'),('live','直播中'),('unavailable','不可回放')]:
            if exc.get(k): yield f'{t} {exc[k]} 次'
    elif isinstance(exc,list):
        for r in exc: yield str(r.get('title',r.get('date','')))+' · '+str(r.get('state','不可回放'))
    for s in report.get('ui_excluded',[]): yield str(s)

def validate_notes(records,notes,reading=False):
    if set(notes)!={v['sub_id'] for v,a in records}: raise ValueError('小结编号未覆盖全部已导出课次')
    for v,a in records:
        sid=v['sub_id'];n=notes[sid]
        fields=['topic','first'] if n.get('fragment') else (['topic','cues'] if reading else ['topic','first','second','tip','cues'])
        if not all(n.get(k,'').strip() for k in fields): raise ValueError(sid+' 小结不完整')
        if bool(n.get('question'))!=bool(n.get('answer')): raise ValueError(sid+' 自测题与答案需成对')
        stamps=re.findall(r'(?<!\d)(\d+):(\d\d)(?!\d)',n.get('cues',''))
        if not stamps and not n.get('fragment'): raise ValueError(sid+' 缺少定位时间')
        for m,s in stamps:
            if int(s)>=60 or min(abs(x['BeginSec']-int(m)*60-int(s)) for x in a)>2:
                raise ValueError(sid+' 时间点与原文不匹配 '+m+':'+s)

def build(folder,report,records,notes,summary):
    title=report['course_title'];cid=digits(report['course_id'])
    site=report['site']
    if site not in SITES: raise ValueError('非课程域名')
    lab='逐课小结' if summary else '课堂字幕阅读稿'
    d=start(lab,title,cid)
    p=para(d,0,5,20);anchor(p,'contents',0)
    link(p,'百步梯学堂    /    打开课程目录 ↗',f'https://{site}/coursedetail?course_id={cid}',10)
    p=para(d,3,6,35,sty='Title');add(p,title,21,ink,True);add(p,'  '+lab,17,sea,True)
    p=para(d,4,7,24);stripe(p)
    add(p,'  '+f'{len(records)} 次回放含字幕    /    {sum(v["count"] for v,a in records):,} 条    /    {sum(v["chars"] for v,a in records):,} 字符',11,sea,True)
    hint='按讲授顺序归纳。解题提示和自测为整理内容，公式与数字请结合板书复核。' if summary else '根据平台转写分段，略去独立语气词。术语、数字与公式可能有误，请对照回放。'
    add(para(d),hint+'每次回放为一单元，时间按累计分、秒表示。按住 Ctrl 单击课名跳转。',10.5)
    tests=[]
    for i,(v,a) in enumerate(records,1):
        sid=v['sub_id'];n=notes[sid]
        p=para(d,0,2,19)
        if i%2: stripe(p,'F2F6F8')
        add(p,'  '+v['title']+'   ',10,muted);link(p,n['topic'],'L'+sid,10.5,ink)
        if n.get('fragment'): add(p,'   片段不足',9,gold)
        if summary and n.get('question') and not n.get('fragment'): tests.append((v,n))
    if tests: link(para(d,6),'自测参考答案 →','answers',10)
    missing=list(gaps(report))
    if missing:
        add(para(d,6,2,18,True),'未收录课次',11,sea,True)
        add(para(d,0,2,17),'　'.join(missing),9.5,muted)
    for i,(v,a) in enumerate(records,1):
        sid=digits(v['sub_id']);n=notes[sid];frag=n.get('fragment',False)
        p=para(d,10,3,26,True,not summary or i%2==1,'Heading 1')
        anchor(p,'L'+sid,i);add(p,v['title']+'   ',12,sea,True);add(p,n['topic'],14,ink,True)
        p=para(d,0,8,20,True);stripe(p)
        add(p,'  '+(v.get('teacher') or '')+f'   {len(a)} 条    {tm(v["start"])} – {tm(v["end"])}    ',9.5,muted)
        url=f'https://{site}/livingroom?course_id={cid}&sub_id={sid}&tenant_code='+digits(report['tenant'])
        link(p,'回放 ↗',url,9);link(p,'     返回索引','contents',9)
        if frag:
            add(para(d),'字幕残缺  ·  '+n['first'],10.5,gold,True)
        elif summary:
            for key,label in [('first','前段'),('second','后段'),('tip','复习提示')]:
                p=para(d,0,5,19);add(p,label+'　',10,sea,True);add(p,n[key],11)
        if n.get('cues'):
            p=para(d,0,6,18);add(p,'回看定位　',10,sea,True);add(p,n['cues'],10,muted)
        if summary and not frag and n.get('question'):
            p=para(d,0,6,19);stripe(p,'FFF4E8')
            add(p,f'自测 {i:02}   ',10,gold,True);add(p,n['question'],10.5);link(p,'    答案 ↗','A'+sid,9,gold)
        if not summary:
            for t,s in paragraphs(a,frag,n.get('fixes',{})):
                p=para(d,0,3 if frag else 5,18 if frag else 19)
                fmt=p.paragraph_format;fmt.left_indent=Cm(1.56);fmt.first_line_indent=Cm(-1.56);fmt.tab_stops.add_tab_stop(Cm(1.56))
                add(p,tm(t)+'\t',9,sea,True);add(p,s,11.5,body,False,'宋体')
    if tests:
        p=para(d,0,8,30,True,True,'Heading 1');anchor(p,'answers',len(records)+1)
        add(p,'自测参考答案',17,ink,True);link(p,'     返回索引','contents',9)
        for i,(v,n) in enumerate(tests,len(records)+2):
            p=para(d,0,8,19);anchor(p,'A'+v['sub_id'],i)
            if i%2: stripe(p,'F2F6F8')
            link(p,v['title']+'   ','L'+v['sub_id'],10);add(p,n['answer'],10.5)
    file=folder/(safe(title)+'_'+lab+'.docx');d.save(file)
    root=Document(file)._element
    refs=set(root.xpath('//w:hyperlink/@w:anchor'))
    if refs-set(root.xpath('//w:bookmarkStart/@w:name')): raise ValueError('内部链接异常')
    with zipfile.ZipFile(file) as z:
        if z.testzip() or z.read('word/_rels/document.xml.rels').count(b'/livingroom?')!=len(records):
            raise ValueError('Word 结构或课程链接异常')
    print(file.name,len(records),'课次',len(refs),'个跳转目标')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--prepare',type=Path);g.add_argument('--notes',type=Path)
    p.add_argument('--out',type=Path);p.add_argument('--only',choices=['reading','summary'])
    args=p.parse_args();report=read(args.folder/REPORT)
    records=[(v,verify(args.folder,v)) for v in report['results'] if v['status']=='exported']
    if not records: p.error('没有可用于整理的字幕')
    if args.prepare: prepare(records,args.prepare)
    else:
        notes=read(args.notes);validate_notes(records,notes,args.only=='reading')
        with tempfile.TemporaryDirectory() as tmp:
            if args.only!='summary': build(Path(tmp),report,records,notes,False)
            if args.only!='reading': build(Path(tmp),report,records,notes,True)
            publish(Path(tmp),args.out or args.folder)
