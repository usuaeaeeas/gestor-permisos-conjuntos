import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn as _qn, nsdecls
from lxml import etree
MN='http://schemas.openxmlformats.org/officeDocument/2006/math'
def qn(t): return '{%s}%s'%(MN,t[2:]) if t.startswith('m:') else _qn(t)
def me(t,*k):
    e=etree.SubElement(etree.Element('x',nsmap={'m':MN}),qn('m:'+t)); e.getparent().remove(e)
    for c in k: e.append(c)
    return e
def mr(t,up=False):
    r=me('r')
    if up:
        p=me('rPr'); s=me('sty'); s.set(qn('m:val'),'p'); p.append(s); r.append(p)
    r.append(parse_xml('<w:rPr %s><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>%s</w:rPr>'%(nsdecls('w'),'<w:sz w:val="%d"/>'%int(MSIZE*2) if MSIZE else '')))
    x=me('t'); x.text=t; x.set('{http://www.w3.org/XML/1998/namespace}space','preserve'); r.append(x); return r
MSIZE=None
DISPLAY=False
def brace(s,i):
    assert s[i]=='{',s[i:]; k=0
    for j in range(i,len(s)):
        k+=(s[j]=='{')-(s[j]=='}')
        if k==0: return s[i+1:j],j+1
    raise ValueError(s)
def arg(s,i):
    return brace(s,i) if s[i]=='{' else (s[i],i+1)
NARY={'\\sum':'∑','\\U':'⋃','\\I':'⋂'}
def math(s):
    """a_i, a_{..}, a^{..}, \\sum_{}^{}{}, \\U (unión), \\I (intersección), \\t{texto}, \\{ \\}"""
    out=[]; i=0
    while i<len(s):
        key=next((k for k in NARY if s.startswith(k+'_',i)),None)
        if key:
            i+=len(key); sup=''; sub,i=arg(s,i+1)
            if i<len(s) and s[i]=='^': sup,i=arg(s,i+1)
            body,i=brace(s,i)
            pr=me('naryPr'); c=me('chr'); c.set(qn('m:val'),NARY[key]); l=me('limLoc'); l.set(qn('m:val'),'undOvr' if DISPLAY else 'subSup'); pr.append(c); pr.append(l)
            out.append(me('nary',pr,me('sub',*math(sub)),me('sup',*math(sup)),me('e',*math(body)))); continue
        if s.startswith('\\t{',i):
            t,i=brace(s,i+2); base=[mr(t,True)]
        elif s[i]=='\\': base=[mr(s[i+1])]; i+=2
        else:
            j=i+1
            if not (j<len(s) and s[j] in '_^'):
                while j<len(s) and s[j] not in '_^\\' and not (j+1<len(s) and s[j+1] in '_^'): j+=1
            base=[mr(s[i:j])]; i=j
        sub=sup=None
        while i<len(s) and s[i] in '_^':
            if s[i]=='_': sub,i=arg(s,i+1)
            else: sup,i=arg(s,i+1)
        if sub is not None and sup is not None: out.append(me('sSubSup',me('e',*base),me('sub',*math(sub)),me('sup',*math(sup))))
        elif sub is not None: out.append(me('sSub',me('e',*base),me('sub',*math(sub))))
        elif sup is not None: out.append(me('sSup',me('e',*base),me('sup',*math(sup))))
        else: out+=base
    return out
d=Document()
NAVY=RGBColor(0x1b,0x2f,0x5b)
def font(st,name,size,bold=None,color=None,italic=None):
    f=st.font; f.name=name; f.size=Pt(size); f.bold=bold; f.italic=italic
    rf=st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'): rf.set(qn(a),name)
    for a in ('w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme'):
        if rf.get(qn(a)): del rf.attrib[qn(a)]
    if color is not None: f.color.rgb=color
T='Times New Roman'
n=d.styles['Normal']; font(n,T,12); pf=n.paragraph_format; pf.line_spacing=1.5; pf.space_after=Pt(8); pf.space_before=Pt(0); pf.alignment=AL.JUSTIFY; pf.widow_control=True
d.styles.element.find(qn('w:docDefaults')).find(qn('w:rPrDefault')).find(qn('w:rPr')).find(qn('w:lang')).set(qn('w:val'),'es-EC')
for l,sz,b,a in ((1,15,0,10),(2,13,14,6)):
    h=d.styles[f'Heading {l}']; font(h,T,sz,True,NAVY); h.paragraph_format.space_before=Pt(b); h.paragraph_format.space_after=Pt(a); h.paragraph_format.keep_with_next=True; h.paragraph_format.alignment=AL.LEFT; h.paragraph_format.line_spacing=1.15
c=d.styles['Caption']; font(c,T,10,False,RGBColor(0,0,0),True); c.paragraph_format.line_spacing=1; c.paragraph_format.space_after=Pt(10); c.paragraph_format.alignment=AL.CENTER
st=d.styles.add_style('Codigo',1); font(st,'Consolas',8.5); st.paragraph_format.line_spacing=1; st.paragraph_format.space_after=Pt(0); st.paragraph_format.alignment=AL.LEFT
st=d.styles.add_style('Celda',1); font(st,T,10); st.paragraph_format.line_spacing=1; st.paragraph_format.space_after=Pt(0); st.paragraph_format.alignment=AL.LEFT
st=d.styles.add_style('Referencia',1); font(st,T,12); st.paragraph_format.left_indent=Cm(1.27); st.paragraph_format.first_line_indent=Cm(-1.27); st.paragraph_format.alignment=AL.LEFT; st.paragraph_format.line_spacing=1.5; st.paragraph_format.space_after=Pt(6)
def rich(p,t,size=None):
    global MSIZE
    MSIZE=size
    for tok in re.split(r'(\$[^$]+\$|`[^`]+`|\*\*.+?\*\*|\*[^*]+\*|\[COMPLETAR[^\]]*\])',t):
        if not tok: continue
        if tok[0]=='$': p._p.append(me('oMath',*math(tok[1:-1]))); continue
        if tok[0]=='`':
            r=p.add_run(tok[1:-1]); r.font.name='Consolas'; r.font.size=Pt((size or 12)-1.5); r._r.get_or_add_rPr().append(OxmlElement('w:noProof'))
        elif tok.startswith('**'): r=p.add_run(tok[2:-2]); r.bold=True
        elif tok[0]=='*': r=p.add_run(tok[1:-1]); r.italic=True
        elif tok.startswith('[COMPLETAR'): r=p.add_run(tok); r.font.highlight_color=7
        else: r=p.add_run(tok)
        if size and tok[0]!='`': r.font.size=Pt(size)
    MSIZE=None
    return p
def P(t,keep=False,style=None):
    p=d.add_paragraph(style=style); rich(p,t)
    if keep: p.paragraph_format.keep_with_next=True
    return p
def H(t,l=1,brk=False):
    h=d.add_heading(t,l)
    if brk: h.paragraph_format.page_break_before=True
    return h
def E(t):
    global DISPLAY
    DISPLAY=True; o=me('oMathPara',me('oMath',*math(t))); DISPLAY=False
    p=d.add_paragraph(); p._p.append(o); p.paragraph_format.space_after=Pt(6); return p
def L(items,num=False):
    for k,t in enumerate(items,1):
        p=d.add_paragraph(); p.paragraph_format.left_indent=Cm(1); p.paragraph_format.first_line_indent=Cm(-.6); p.paragraph_format.space_after=Pt(4); p.paragraph_format.tab_stops.add_tab_stop(Cm(1))
        rich(p,(f'{k}.' if num else '•')+'\t'+t)
AFTER=('w:shd','w:tabs','w:suppressAutoHyphens','w:spacing','w:ind','w:contextualSpacing','w:jc','w:outlineLvl','w:rPr')
def Def(t):
    p=P(t); p.paragraph_format.left_indent=Cm(.4)
    p._p.get_or_add_pPr().insert_element_before(parse_xml('<w:pBdr %s><w:left w:val="single" w:sz="18" w:space="8" w:color="1B2F5B"/></w:pBdr>'%nsdecls('w')),*AFTER)
    return p
def Code(txt,size=8.5):
    ls=txt.strip('\n').split('\n')
    for i,l in enumerate(ls):
        p=d.add_paragraph(style='Codigo'); r=p.add_run(l); r.font.size=Pt(size); r._r.get_or_add_rPr().append(OxmlElement('w:noProof'))
        p.paragraph_format.keep_together=True
        if i<len(ls)-1: p.paragraph_format.keep_with_next=True
        p._p.get_or_add_pPr().insert_element_before(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="F1F3F6"/>'%nsdecls('w')),*AFTER[1:])
    p.paragraph_format.space_after=Pt(10)
TN=FN=0
def Tab(title,head,rows,w,size=10,cap=True):
    global TN, MSIZE
    if cap:
        TN+=1; p=d.add_paragraph(style='Caption'); r=p.add_run(f'Tabla {TN}. '); r.bold=True; r.italic=False; rich(p,title,10); p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(4); p.paragraph_format.space_before=Pt(6)
    t=d.add_table(rows=0,cols=len(w)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    pr=t._tbl.tblPr
    bd=parse_xml('<w:tblBorders %s>'%nsdecls('w')+''.join(f'<w:{s} w:val="single" w:sz="{z}" w:space="0" w:color="{c}"/>' for s,z,c in (('top',8,'1B2F5B'),('bottom',8,'1B2F5B'),('insideH',4,'C9D0DA')))+'</w:tblBorders>')
    mg=parse_xml('<w:tblCellMar %s><w:top w:w="50" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:bottom w:w="50" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'%nsdecls('w'))
    lay=pr.find(qn('w:tblLayout')); lay.addprevious(bd); lay.addnext(mg)
    allr=([head] if head else [])+rows
    for k,row in enumerate(allr):
        r=t.add_row(); tp=r._tr.get_or_add_trPr(); tp.append(OxmlElement('w:cantSplit'))
        if head and k==0: tp.append(OxmlElement('w:tblHeader'))
        for c,x,cw in zip(r.cells,row,w):
            c.width=Cm(cw); p=c.paragraphs[0]; p.style=d.styles['Celda']
            if re.fullmatch(r'\$[^$]+\$',str(x)):      # fórmula sola: Word la centraría
                MSIZE=size; jc=me('jc'); jc.set(qn('m:val'),'left'); p._p.append(me('oMathPara',me('oMathParaPr',jc),me('oMath',*math(x[1:-1])))); MSIZE=None
            else: rich(p,str(x),size)
            if head and k==0:
                c._tc.get_or_add_tcPr().append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="E4EAF4"/>'%nsdecls('w')))
                for q in p.runs: q.bold=True
            if k==0 or (k<len(allr)-1 and len(allr)<11): p.paragraph_format.keep_with_next=True
    for g,cw in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),w): g.set(qn('w:w'),str(int(cw*567)))
    q=d.add_paragraph(); q.paragraph_format.space_after=Pt(4); q.paragraph_format.line_spacing=.6
    return t
def Fig(path,width,title):
    global FN
    FN+=1; p=d.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.line_spacing=1; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(4)
    pic=p.add_run().add_picture(path,width=Cm(width)); pic._inline.docPr.set('descr',re.sub(r'[$`*]','',title))
    q=d.add_paragraph(style='Caption'); r=q.add_run(f'Figura {FN}. '); r.bold=True; r.italic=False; rich(q,title,10)
def field(p,code,ph=''):
    for kind in ('begin',None,'separate','t','end'):
        r=p.add_run()
        if kind is None:
            i=OxmlElement('w:instrText'); i.set(qn('xml:space'),'preserve'); i.text=code; r._r.append(i)
        elif kind=='t': r.text=ph
        else:
            f=OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'),kind); r._r.append(f)
def margins(s):
    s.page_width=Cm(21); s.page_height=Cm(29.7); s.top_margin=s.bottom_margin=Cm(2.5); s.left_margin=Cm(3); s.right_margin=Cm(2.5); s.header_distance=s.footer_distance=Cm(1.25)
