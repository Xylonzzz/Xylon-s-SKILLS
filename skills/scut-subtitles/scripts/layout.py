from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement as OX
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.style import WD_STYLE_TYPE
ink='16314A';sea='00756D';body='243B4D';muted='526B7D';gold='A95821'
def font(run,size=11,color=body,bold=False,face='微软雅黑'):
 run.font.name='Calibri';run.font.size=Pt(size);run.font.color.rgb=RGBColor.from_string(color);run.font.bold=bold
 run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),face)
 return run
def add(p,s,size=11,color=body,bold=False,face='微软雅黑'):return font(p.add_run(s),size,color,bold,face)
def field(p,code):
 f=OX('w:fldSimple');f.set(qn('w:instr'),code);p._p.append(f)
def anchor(p,name,num):
 o=OX('w:bookmarkStart');o.set(qn('w:id'),str(num));o.set(qn('w:name'),name);p._p.append(o)
 o=OX('w:bookmarkEnd');o.set(qn('w:id'),str(num));p._p.append(o)
def link(p,s,tar,size=11,color=sea):
 h=OX('w:hyperlink')
 if tar.startswith('https'):h.set(qn('r:id'),p.part.relate_to(tar,RT.HYPERLINK,is_external=True))
 else:h.set(qn('w:anchor'),tar)
 r=add(p,s,size,color,True);h.append(r._r);p._p.append(h)
def para(d,before=0,after=5,line=19,keep=False,new=False,sty=None):
 p=d.add_paragraph(style=sty);f=p.paragraph_format;f.space_before=Pt(before);f.space_after=Pt(after);f.line_spacing=Pt(line);f.keep_with_next=keep;f.page_break_before=new;f.widow_control=True
 return p
def stripe(p,c='EBF6F4'):
 o=OX('w:shd');o.set(qn('w:fill'),c);p._p.get_or_add_pPr().append(o)
def start(label,title,cid):
 d=Document();sec=d.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=Cm(2.15);sec.top_margin=Cm(2.1);sec.bottom_margin=Cm(2)
 sec.header_distance=sec.footer_distance=Cm(1.05);d.core_properties.title=title+' · '+label
 d.core_properties.author='课堂学习资料';d.core_properties.comments='依据百步梯学堂课程 '+cid+' 整理'
 for style in ('Normal','Heading 1','Heading 2','Title'):
  s=d.styles[style];s.font.name='Calibri';s.font.size=Pt(11);s._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微软雅黑')
 for part,head in [(sec.header,True),(sec.footer,False)]:
  p=part.paragraphs[0];p.paragraph_format.tab_stops.add_tab_stop(Cm(16.6),WD_TAB_ALIGNMENT.RIGHT)
  if head:add(p,title+'     /     '+label+'\t华南理工大学',9,sea,True)
  else:
   add(p,'百步梯学堂     /     课程 '+cid+'\t',9,muted);field(p,'PAGE');add(p,'   /   ',9,muted);field(p,'NUMPAGES')
 return d
