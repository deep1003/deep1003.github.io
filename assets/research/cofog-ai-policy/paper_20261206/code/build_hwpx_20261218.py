"""Build an HWPX (Hangul) document from the COFOG AI policy page (index.html), on the Hancom Normal template."""
import re,sys,zipfile,html,struct
from pathlib import Path
from bs4 import BeautifulSoup,NavigableString
PAGE=Path(sys.argv[1]); TPL=Path(sys.argv[2]); OUT=Path(sys.argv[3])
base=PAGE.parent
z=zipfile.ZipFile(TPL); F={n:z.read(n) for n in z.namelist()}
hdr=F['Contents/header.xml'].decode()
# ---- styles
c0=re.search(r'<hh:charPr id="0".*?</hh:charPr>',hdr,re.S).group(0)
def charpr(i,h,bold=False,color='#000000'):
    s=c0.replace('id="0"',f'id="{i}"',1).replace('height="1000"',f'height="{h}"',1).replace('textColor="#000000"',f'textColor="{color}"',1)
    if bold: s=s.replace('<hh:underline','<hh:bold/><hh:underline',1)
    return s
CH={'body':0,'bold':7,'h1':8,'h2':9,'h3':10,'small':11,'smallb':12,'sub':13,'sig':14,'nsig':15}
newc=[charpr(7,1000,True),charpr(8,1800,True),charpr(9,1400,True),charpr(10,1150,True),charpr(11,900),charpr(12,950,True),charpr(13,1150,False,'#444444'),charpr(14,1000,True,'#C00000'),charpr(15,1000,True,'#0B4FB3')]
hdr=hdr.replace('</hh:charProperties>',''.join(newc)+'</hh:charProperties>').replace('<hh:charProperties itemCnt="7"','<hh:charProperties itemCnt="16"')
p0=re.search(r'<hh:paraPr id="0".*?</hh:paraPr>',hdr,re.S).group(0)
def parapr(i,align='JUSTIFY',prev=0,nxt=0,keep=0,ls=160):
    s=p0.replace('id="0"',f'id="{i}"',1).replace('horizontal="JUSTIFY"',f'horizontal="{align}"').replace('keepWithNext="0"',f'keepWithNext="{keep}"')
    s=s.replace('<hc:prev value="0" unit="HWPUNIT"/>',f'<hc:prev value="{prev}" unit="HWPUNIT"/>').replace('<hc:next value="0" unit="HWPUNIT"/>',f'<hc:next value="{nxt}" unit="HWPUNIT"/>')
    return s.replace('value="160" unit="HWPUNIT"/>',f'value="{ls}" unit="HWPUNIT"/>')
PP={'body':20,'center':21,'head':22,'cell':23,'cap':24,'ftitle':25}
newp=[parapr(20,'JUSTIFY',0,600),parapr(21,'CENTER',600,300,0,130),parapr(22,'LEFT',1800,600,1),parapr(23,'LEFT',0,0,0,130),parapr(24,'JUSTIFY',0,300,0,140),parapr(25,'CENTER',900,300,1,130)]
hdr=hdr.replace('</hh:paraProperties>',''.join(newp)+'</hh:paraProperties>').replace('<hh:paraProperties itemCnt="20"','<hh:paraProperties itemCnt="26"')
bf='<hh:borderFill id="3" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0"><hh:slash type="NONE" Crooked="0" isCounter="0"/><hh:backSlash type="NONE" Crooked="0" isCounter="0"/>'+''.join(f'<hh:{s}Border type="SOLID" width="0.12 mm" color="#000000"/>' for s in ['left','right','top','bottom'])+'<hh:diagonal type="SOLID" width="0.1 mm" color="#000000"/></hh:borderFill>'
hdr=hdr.replace('</hh:borderFills>',bf+'</hh:borderFills>').replace('<hh:borderFills itemCnt="2"','<hh:borderFills itemCnt="3"')
# ---- body
sec=F['Contents/section0.xml'].decode()
first_p=re.search(r'<hp:p .*?</hp:p>',sec,re.S).group(0)
first_p=re.sub(r'<hp:linesegarray>.*?</hp:linesegarray>','',first_p,flags=re.S)
out=[];pid=[10];images=[];zo=[0]
TW=42520; MAXH=60000
def esc(t): return html.escape(t,quote=False)
def para(runs,pp='body'):
    pid[0]+=1
    r=''.join(f'<hp:run charPrIDRef="{CH[c]}"><hp:t>{esc(t)}</hp:t></hp:run>' for t,c in runs if t)
    if not r: r='<hp:run charPrIDRef="0"><hp:t/></hp:run>'
    return f'<hp:p id="{pid[0]}" paraPrIDRef="{PP[pp]}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0">{r}</hp:p>'
def clean(t): return re.sub(r'\s+',' ',t).strip()
def runs_of(el,base_c='body'):
    rs=[]
    for d in el.descendants:
        if isinstance(d,NavigableString):
            if d.parent.name in('script','style'): continue
            bold=any(p.name in('strong','b') for p in d.parents if p is not el and p is not None) 
            sg=any('sig' in (p.get('class') or []) for p in d.parents if p is not None and hasattr(p,'get'))
            ns=any('nsig' in (p.get('class') or []) for p in d.parents if p is not None and hasattr(p,'get'))
            rs.append((str(d),'nsig' if ns and base_c=='body' else 'sig' if sg and base_c=='body' else ('bold' if bold and base_c=='body' else base_c)))
    # merge & normalise whitespace
    m=[]
    for t,c in rs:
        t=re.sub(r'\s+',' ',t)
        if m and m[-1][1]==c: m[-1]=(m[-1][0]+t,c)
        else: m.append((t,c))
    if m: m[0]=(m[0][0].lstrip(),m[0][1]); m[-1]=(m[-1][0].rstrip(),m[-1][1])
    return m
def png_size(p):
    b=open(p,'rb').read(32); return struct.unpack('>II',b[16:24])
def pic(src):
    p=base/src.split('?')[0]
    if not p.exists() or p.suffix.lower()!='.png': return None
    w,h=png_size(p); W=TW; H=int(W*h/w)
    if H>MAXH: H=MAXH; W=int(H*w/h)
    n=len(images)+1; images.append((f'image{n}',p)); zo[0]+=1; pid[0]+=1
    dw,dh=w*75,h*75
    return (f'<hp:p id="{pid[0]}" paraPrIDRef="{PP["center"]}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="0">'
      f'<hp:pic id="{1000+n}" zOrder="{zo[0]}" numberingType="PICTURE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" href="" groupLevel="0" instid="{2000+n}" reverse="0">'
      f'<hp:offset x="0" y="0"/><hp:orgSz width="{W}" height="{H}"/><hp:curSz width="{W}" height="{H}"/><hp:flip horizontal="0" vertical="0"/>'
      f'<hp:rotationInfo angle="0" centerX="{W//2}" centerY="{H//2}" rotateimage="1"/>'
      '<hp:renderingInfo><hc:transMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/><hc:scaMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/><hc:rotMatrix e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/></hp:renderingInfo>'
      f'<hp:imgRect><hc:pt0 x="0" y="0"/><hc:pt1 x="{W}" y="0"/><hc:pt2 x="{W}" y="{H}"/><hc:pt3 x="0" y="{H}"/></hp:imgRect>'
      f'<hp:imgClip left="0" right="{dw}" top="0" bottom="{dh}"/><hp:inMargin left="0" right="0" top="0" bottom="0"/><hp:imgDim dimwidth="{dw}" dimheight="{dh}"/>'
      f'<hc:img binaryItemIDRef="image{n}" bright="0" contrast="0" effect="REAL_PIC" alpha="0"/><hp:effects/>'
      f'<hp:sz width="{W}" widthRelTo="ABSOLUTE" height="{H}" heightRelTo="ABSOLUTE" protect="0"/>'
      '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
      '<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:shapeComment/></hp:pic></hp:run></hp:p>')
def table(t):
    rows=[r for r in t.find_all('tr')]
    grid={};R=len(rows);C=0;cells=[]
    for ri,tr in enumerate(rows):
        ci=0
        for td in tr.find_all(['td','th'],recursive=False):
            while (ri,ci) in grid: ci+=1
            cs=int(td.get('colspan',1) or 1); rs=int(td.get('rowspan',1) or 1)
            for a in range(rs):
                for b in range(cs): grid[(ri+a,ci+b)]=1
            cells.append((ri,ci,rs,cs,td)); ci+=cs; C=max(C,ci)
    if not cells: return ''
    cw=TW//C; zo[0]+=1; pid[0]+=1
    trs=[]
    for ri in range(R):
        tcs=''
        for (r,c,rs,cs,td) in [x for x in cells if x[0]==ri]:
            txt=clean(td.get_text(' '))
            cc='smallb' if td.name=='th' else 'small'
            pid[0]+=1
            inner=f'<hp:p id="{pid[0]}" paraPrIDRef="{PP["cell"]}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="{CH[cc]}"><hp:t>{esc(txt)}</hp:t></hp:run></hp:p>'
            tcs+=(f'<hp:tc name="" header="{1 if td.name=="th" else 0}" hasMargin="0" protect="0" editable="0" dirty="0" borderFillIDRef="3">'
                  f'<hp:subList id="" textDirection="HORIZONTAL" lineWrap="BREAK" vertAlign="CENTER" linkListIDRef="0" linkListNextIDRef="0" textWidth="0" textHeight="0" hasTextRef="0" hasNumRef="0">{inner}</hp:subList>'
                  f'<hp:cellAddr colAddr="{c}" rowAddr="{r}"/><hp:cellSpan colSpan="{cs}" rowSpan="{rs}"/><hp:cellSz width="{cw*cs}" height="{1200*rs}"/><hp:cellMargin left="283" right="283" top="141" bottom="141"/></hp:tc>')
        trs.append(f'<hp:tr>{tcs}</hp:tr>')
    tid=pid[0]
    return (f'<hp:p id="{tid}" paraPrIDRef="{PP["body"]}" styleIDRef="0" pageBreak="0" columnBreak="0" merged="0"><hp:run charPrIDRef="0">'
            f'<hp:tbl id="{3000+tid}" zOrder="{zo[0]}" numberingType="TABLE" textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" pageBreak="CELL" repeatHeader="1" rowCnt="{R}" colCnt="{C}" cellSpacing="0" borderFillIDRef="3" noAdjust="0">'
            f'<hp:sz width="{cw*C}" widthRelTo="ABSOLUTE" height="{1200*R}" heightRelTo="ABSOLUTE" protect="0"/>'
            '<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" vertRelTo="PARA" horzRelTo="PARA" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
            '<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:inMargin left="283" right="283" top="141" bottom="141"/>'
            +''.join(trs)+'</hp:tbl></hp:run></hp:p>')
BLOCK={'p','h1','h2','h3','h4','h5','figure','table','div','section','aside','details','summary','ul','ol','li','figcaption','header','main','blockquote','dl','dt','dd','a'}
def has_block(el): return any(getattr(c,'name',None) in BLOCK-{'a'} for c in el.children)
def walk(el):
    for c in el.children:
        n=getattr(c,'name',None)
        if n is None:
            t=clean(str(c))
            if t and el.name not in('body',): out.append(para([(t,'body')]))
            continue
        if n in('script','style','nav','footer','svg','button','input','label','span') and not (n=='span' and clean(c.get_text())): continue
        if c.get('aria-hidden')=='true': continue
        if n=='h1': out.append(para([(clean(c.get_text()),'h1')],'center'))
        elif n=='h2': out.append(para([(clean(c.get_text()),'h2')],'head'))
        elif n in('h3','h4','h5'): out.append(para([(clean(c.get_text()),'h3')],'head'))
        elif n=='summary': out.append(para([(clean(c.get_text()),'h3')],'head'))
        elif n=='img':
            x=pic(c.get('src','')); 
            if x: out.append(x)
        elif n=='table': out.append(table(c))
        elif n=='figure' or n=='figcaption' or n=='a' and c.find('img'): walk(c)
        elif n in('p','li','dt','dd') and not has_block(c):
            cls=' '.join(c.get('class',[]))
            if c.find('img'): walk(c); continue
            rs=runs_of(c)
            if 'figure-title' in cls: out.append(para([(clean(c.get_text()),'smallb')],'ftitle'))
            elif el.name=='figcaption' or 'table-note' in cls or c.find_parent(class_='footnotes') or c.find_parent(class_='section-footnotes'): out.append(para([(t,'small' if cc=='body' else 'smallb') for t,cc in rs],'cap'))
            else: out.append(para(rs))
        else: walk(c)
soup=BeautifulSoup(open(PAGE,encoding='utf-8'),'lxml')
for s in soup.find_all(id=['research-log'])+soup.find_all(class_='doc-downloads'): s.decompose()
walk(soup.body.find('header')); walk(soup.body.find('main'))
body=first_p+''.join(out)
sec=re.sub(r'(<hs:sec [^>]*>).*(</hs:sec>)',lambda m:m.group(1)+body+m.group(2),sec,flags=re.S)
hpf=F['Contents/content.hpf'].decode()
items=''.join(f'<opf:item id="{i}" href="BinData/{i}.png" media-type="image/png" isEmbeded="1"/>' for i,_ in images)
hpf=hpf.replace('</opf:manifest>',items+'</opf:manifest>').replace('<opf:title/>','<opf:title>'+esc(clean(soup.find('h1').get_text()))+'</opf:title>')
with zipfile.ZipFile(OUT,'w') as o:
    o.writestr(zipfile.ZipInfo('mimetype'),F['mimetype'],compress_type=zipfile.ZIP_STORED)
    for n,b in F.items():
        if n=='mimetype': continue
        if n=='Contents/header.xml': b=hdr.encode()
        elif n=='Contents/section0.xml': b=sec.encode()
        elif n=='Contents/content.hpf': b=hpf.encode()
        elif n=='Preview/PrvText.txt': b=clean(soup.find('h1').get_text()).encode('utf-8')
        o.writestr(n,b,compress_type=zipfile.ZIP_DEFLATED)
    for i,p in images: o.write(p,f'BinData/{i}.png',compress_type=zipfile.ZIP_STORED)
print('paragraphs',len(out),'images',len(images),'tables',body.count('<hp:tbl '))
