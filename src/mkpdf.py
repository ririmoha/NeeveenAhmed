import re,json,io
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.utils import ImageReader
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image,ImageFont,ImageDraw
for n in ["Ar300","Ar500","Bod","Out200","Out300","Out400"]: pdfmetrics.registerFont(TTFont(n,f"fonts/{n}.ttf"))
H=open("/mnt/user-data/outputs/neeveen-portfolio.html").read()
def js(n): return json.loads(re.search(r"const "+n+r"=(\[.*?\]);\n",H,re.S).group(1))
SK,MEN,MAR,ST,CL=[js(x) for x in ["SK","MEN","MAR","ST","CL"]]
CATS=js("CATS") if False else json.loads(re.search(r"const CATS=(\[.*?\]);\nconst \$",H,re.S).group(1))
W,Hh=810,1440
INK,FOR,EM,BE,IV=map(HexColor,["#050807","#071B15","#0B241C","#B8AE96","#F2F0E9"])
c=canvas.Canvas("/mnt/user-data/outputs/Neeveen_Ahmed_Portfolio_2026.pdf",pagesize=(W,Hh))
c.setTitle("Neeveen Ahmed Alshamleh — Portfolio 2026");c.setAuthor("Neeveen Ahmed Alshamleh")
rs=arabic_reshaper.ArabicReshaper(configuration={'support_ligatures':True})
_F={}
def PF(f,sz):
    k=(f,sz)
    if k not in _F: _F[k]=ImageFont.truetype(f'fonts/{f}.ttf',int(sz*4),layout_engine=ImageFont.Layout.RAQM)
    return _F[k]
def arw(s,f,sz): return PF(f,sz).getlength(s,direction='rtl',language='ar')/4
def A(s): return s
def wrap(s,f,sz,mw):
    L,cur=[],""
    for w in s.split(" "):
        t=(cur+" "+w).strip()
        if (arw(t,f,sz) if f.startswith('Ar') else pdfmetrics.stringWidth(t,f,sz))>mw and cur: L.append(cur);cur=w
        else: cur=t
    return L+[cur]
def txt(x,y,s,f,sz,col=IV,al="l",ar=False,sp=0):
    c.setFont(f,sz);c.setFillColor(col)
    if ar:
        fo=PF(f,sz);asc,desc=fo.getmetrics();w=int(fo.getlength(s,direction='rtl',language='ar'))+16
        im=Image.new('RGBA',(w,asc+desc+8),(0,0,0,0));ImageDraw.Draw(im).text((8,0),s,font=fo,fill=(int(col.red*255),int(col.green*255),int(col.blue*255),255),direction='rtl',language='ar')
        b=io.BytesIO();im.save(b,'PNG');b.seek(0);iw,ih=w/4,(asc+desc+8)/4
        dx=x-iw+2 if al=='r' else x-iw/2 if al=='c' else x-2
        c.drawImage(ImageReader(b),dx,y-desc/4-2,iw,ih,mask='auto');return
    if sp: 
        t=c.beginText();t.setFont(f,sz);t.setCharSpace(sp);t.setFillColor(col)
        w=pdfmetrics.stringWidth(s,f,sz)+sp*len(s)
        t.setTextOrigin(x-(w if al=="r" else w/2 if al=="c" else 0),y);t.textOut(s);c.drawText(t);return
    {"l":c.drawString,"r":c.drawRightString,"c":c.drawCentredString}[al](x,y,s)
def fitsz(t,f,sz,mw):
    while (arw(t,f,sz) if f.startswith('Ar') else pdfmetrics.stringWidth(t,f,sz))>mw and sz>8: sz-=.5
    return sz
def para(x,y,s,f,sz,lead,mw,col=IV,ar=False,al=None):
    for ln in wrap(s,f,sz,mw):
        txt(x if not ar else x+mw,y,ln,f,sz,col,"r" if ar else "l",ar);y-=lead
    return y
def page(bg=FOR,mark=True,wm=True):
    c.setFillColor(bg);c.rect(0,0,W,Hh,fill=1,stroke=0)
    c.setFillColor(EM);c.setFillAlpha(.5);c.circle(W*.8,Hh*.82,520,fill=1,stroke=0);c.circle(W*.1,Hh*.15,420,fill=1,stroke=0);c.setFillAlpha(1)
    if mark:
        c.saveState();c.setFillColor(BE);c.setFillAlpha(.06)
        p=c.beginPath();pts=[(405,1200),(650,760),(560,760),(320,885),(255,760),(170,760),(310,1000),(490,910),(415,1060),(365,975),(300,1005)]
        p.moveTo(*pts[0]);[p.lineTo(*q) for q in pts[1:]];p.close();c.drawPath(p,fill=1,stroke=0);c.restoreState()
    if wm:
        c.saveState();c.translate(W-45,Hh);c.rotate(-90);c.setFillColor(BE);c.setFillAlpha(.07);c.setFont("Out200",110);c.drawString(0,0,"N E E V E E N   A H M E D");c.restoreState()
def img(path,x,y,w,h,mode="cover",dark=0):
    im=Image.open(path).convert("RGB");iw,ih=im.size
    if mode=="cover":
        s=max(w/iw,h/ih);nw,nh=iw*s,ih*s;cx,cy=(iw-w/s)/2,(ih-h/s)/2
        im=im.crop((int(cx),int(cy),int(cx+w/s),int(cy+h/s)));iw,ih=im.size;dw,dh,dx,dy=w,h,x,y
    else:
        s=min(w/iw,h/ih);dw,dh=iw*s,ih*s;dx,dy=x+(w-dw)/2,y+(h-dh)/2
    b=io.BytesIO();im.save(b,'JPEG',quality=82);b.seek(0);c.drawImage(ImageReader(b),dx,dy,dw,dh)
    if dark: c.setFillColor(INK);c.setFillAlpha(dark);c.rect(dx,dy,dw,dh,fill=1,stroke=0);c.setFillAlpha(1)
def line(x1,y1,x2,y2,w=1,col=BE):
    c.setStrokeColor(col);c.setLineWidth(w);c.line(x1,y1,x2,y2)
def hdr(en,ar=None):
    txt(70,1330,en,"Out300",30,IV,sp=.5)
    if ar: txt(W-70,1296,ar,"Ar300",17,BE,"r",True)
    line(70,1275,W-70,1275,.6)
# 1 cover
page();txt(0+4,1400,"",'Out300',1)
c.setFillColor(BE);c.rect(0,1396,416,5,fill=1,stroke=0);txt(14,1366,"NEEVEEN AHMED ALSHAMLEH","Out400",19,IV,sp=2)
txt(54,640,"HELLO, I AM NEEVEEN","Out400",31,IV,sp=1.5)
txt(54,586,"I’M A GRAPHIC DESIGNER","Bod",52,IV);txt(54,532,"& CONTENT CREATOR","Bod",52,BE)
line(54,505,260,505,2,IV)
c.setFillColor(BE);c.rect(36,420,7,70,fill=1,stroke=0)
txt(62,462,"ARE YOU LOOKING FOR A CREATIVE DESIGNER","Out400",22,IV,sp=1.2);txt(62,432,"WHO WORKS HARD BUT STAYS HUMBLE?","Out400",22,IV,sp=1.2)
txt(W/2,70,"WELCOME TO MY WORLD","Out400",23,IV,"c",sp=2.5);c.showPage()
# 2 about
page()
AR=["خبرة في التسويق الرقمي وتصميم وإدارة صفحات السوشال ميديا","وخبرة في كتابة المحتوى والحملات الاعلانية، خبرة 5 سنوات في المجال","كتابة الخطط التسويقية والافكار الابداعية للحملات الإعلانية والمحتوى الاعلاني","مهتمة بالتصاميم والديكور وترجمة عناصر التكوين لتصاميم ملهمة","وتطوير الافكار وتطوير الأعمال، خبرة في تصميم القوالب الفنية الالكترونية","وصناعة المحتوى الفني وإدارته، تنظيم افكار المشاريع الصغيرة","تنظيم تسلسل الانتشار والدعاية، هاوية تصوير، مهتمة في تطوير الذات"]
EN=["Experienced in digital marketing, social media management, and content creation. Over 5 years of expertise in developing marketing strategies, crafting creative campaign ideas, and producing impactful advertising content.","Passionate about design and décor, with a strong ability to translate visual elements into inspiring and cohesive designs.","Skilled in concept development, business growth strategies, and the creation of digital artistic templates.","Proficient in artistic content production and management, as well as organizing concepts for small business projects.","Experienced in planning promotional sequences and brand exposure strategies.","A photography enthusiast with a deep interest in self-development and continuous learning."]
c.setFillColor(BE);c.rect(W-62,1080,5,260,fill=1,stroke=0)
txt(W-90,1250,"عني","Ar500",44,IV,"r",True);txt(W-150,1300,"”","Bod",70,BE,"r")
y=1190
for s in AR: y=para(70,y,s,"Ar300",21,40,W-170,IV,True)
c.setFillColor(BE);c.rect(56,700,5,76,fill=1,stroke=0);txt(78,730,"”","Bod",70,BE);txt(70,640,"ABOUT ME","Out300",64,IV)
y=600
for s in EN: y=para(70,y,s,"Out300",21,32,W-170)-10
c.showPage()
# 3 skills
page();line(W/2,1230,W/2,300,1.2)
txt(W/2+34,1230,"SKILLS","Out300",50,BE);line(W/2+34,1195,W/2+180,1195,3,IV)
txt(W/2-34,1230,"المهارات","Ar300",44,BE,"r",True);line(W/2-190,1195,W/2-34,1195,3,IV)
y=1130
for en,ar in SK:
    lines=wrap(en,"Out300",24,W/2-100);yy=y
    for l in lines: txt(W/2+34,yy,l,"Out300",24,IV,sp=.4);yy-=34
    la=wrap(ar,"Ar300",22,W/2-100);ya=y
    for l in la: txt(W/2-34,ya,l,"Ar300",22,IV,"r",True);ya-=36
    y=min(yy,ya)-52
c.showPage()
# 4 philosophy
page();hdr("CREATIVE PHILOSOPHY")
PH=["أصيغ الفكرة إلى إحساس، وأحوّل التفاعل إلى فن.","أكتب ليُقرأ، أبتكر ليُشارك، وأدير المنصات كأنها مسرح تُعرض عليه أفضل العروض.","أجيد الغوص في بحر ابتكار المحتوى، وأجعل كل منشور يُحدث صدى.","لي عين ترى الترند قبل أن يولد، ولمسة تحوّل كل حساب رقمي إلى علامة تترك أثراً.","صناعة المحتوى بالنسبة لي ليست مهمة ……… إنها طريقتي لصناعة التغيير"]
y=1190
for i,s in enumerate(PH):
    y=para(70,y,s,"Ar300",27,52,W-140,BE if i==0 else IV,True);line(70,y+22,W-70,y+22,.4);y-=24
img("img/strip4.jpg",0,330,W,330*0+300,"cover")
txt(W-70,200,"أقدر اقرأ","Ar300",32,IV,"r",True);txt(W-70+0,150,"فكرتك","Ar300",56,BE,"r",True);txt(W-70,100,"وأصيغها بطريقة تبهرك","Ar300",30,IV,"r",True)
c.showPage()
# categories
COVER={1:"cover12",2:"cover17",3:"cover20",4:"cover23"}
TT={1:("WEBSITE","BANNERS"),2:("CO","PROFILES"),3:("LOGOS","& MORE"),4:("PRINTED","DESIGN")}
def divider(ci,cat):
    if ci in COVER: img(f"img/{COVER[ci]}.jpg",0,0,W,Hh,"cover",.55)
    else: page()
    c.setFillColor(EM);c.setFillAlpha(.82);c.rect(82,310,646,820,fill=1,stroke=0);c.setFillAlpha(1)
    a,b=TT.get(ci,("SOCIAL MEDIA","LAYOUT & BRANDING"))
    txt(W/2,740,a,"Bod",70 if len(a)<9 else 50,IV,"c");txt(W/2,660,b,"Bod",44 if len(b)<12 else 34,IV,"c")
    txt(W/2,590,cat["ar"],"Ar300",15,BE,"c",True)
    txt(W/2,420,f"0{ci+1}","Bod",40,BE,"c")
    c.showPage()
def grid(paths,title,cat,sub=None):
    n=len(paths);per=9 if n>4 else 4 if n>1 else 1
    for s in range(0,n,per):
        ch=paths[s:s+per];page();hdr(cat["t"].upper() if len(cat["t"])<30 else cat["t"].upper()[:30],cat["ar"] if len(cat["ar"])<60 else None)
        txt(70,1235,title,"Bod",24,BE)
        if n>per: txt(W-70,1235,f"{s//per+1} / {-(-n//per)}","Out300",12,BE,"r",sp=2)
        x0,y0,w,h=70,70,W-140,1130
        k=len(ch);cols=1 if k==1 else 2 if k<=4 else 3;rows=-(-k//cols);gap=14
        cw=(w-gap*(cols-1))/cols;chh=(h-gap*(rows-1))/rows if k>1 else h
        if k>1: chh=min(chh,cw*1.35)
        top=y0+h
        for i,p in enumerate(ch):
            r,cc=divmod(i,cols);x=x0+cc*(cw+gap);y=top-(r+1)*chh-r*gap
            c.setFillColor(EM);c.rect(x,y,cw,chh,fill=1,stroke=0);img(f"img/{p}.jpg",x,y,cw,chh,"contain")
        c.showPage()
for ci,cat in enumerate(CATS):
    divider(ci,cat)
    for p in cat["p"]: grid(p["im"],p["n"],cat)
# process
page();hdr("WORK PROCESS","")
txt(W-70,1230,"أسير على منهجية مدروسة","Ar300",40,IV,"r",True);txt(W-70,1180,"ومراحل ذكية","Ar300",40,IV,"r",True)
txt(W-70,1135,"النتيجة عمل متكامل وبراند يترك أثر","Ar300",22,BE,"r",True)
y=1050
for i,(t,sub,body) in enumerate(ST):
    txt(70,y-40,str(i+1),"Bod",110,Color(.72,.68,.59,.3))
    txt(W-70,y,t,"Ar500",27,IV,"r",True);txt(W-70,y-34,sub,"Ar300",17,BE,"r",True)
    para(W-70-560,y-72,body,"Ar300",19,31,560,IV,True)
    if i<5: line(70,y-148,W-70,y-148,.4)
    y-=176
c.showPage()
# some skills
page();hdr("SOME SKILLS","مهارات اتقنها")
y=1220
for s in MAR[:6]: y=para(60,y,s,"Ar300",21,38,W-130,IV,True)-18
y-=20;line(70,y,W-70,y,.5);y-=40
txt(70,y,"SOME SKILLS","Out300",36,IV);y-=44
for s in MEN[:8]: y=para(70,y,s,"Out300",18,28,W-150)-12
c.showPage()
page();hdr("SOME SKILLS (CONT.)")
y=1220
for s in MAR[6:]: y=para(60,y,s,"Ar300",21,38,W-130,IV,True)-18
y-=20;line(70,y,W-70,y,.5);y-=40
for s in MEN[8:]: y=para(70,y,s,"Out300",18,28,W-150)-12
c.showPage()
# clients
page();hdr("PLACES I WORKED WITH","جهات وأماكن عملت معها")
y=1230
for t in ["شركاء نجاحي هم أصدقائي","فأنا لازلت على علاقة رائعة معهم..","وهذا هو ما أطمح له من خلال عملي معك أن نصبح أفضل الاصدقاء"]: txt(W-70,y,t,"Ar300",19,IV,"r",True);y-=34
y=para(70,y-10,"My success partners are my friends — I still share a wonderful bond with them. That’s exactly what I aspire to achieve with you: to become the best of friends through our work together.","Out300",13,20,W-140)-14
line(70,y,W-70,y,2,IV);y-=30
for en,ar in CL[:30 if False else 24]:
    if y<110: break
    ly=txt(70,y,en,"Out300",fitsz(en,"Out300",14,320),IV);txt(W-70,y,ar,"Ar300",fitsz(ar,"Ar300",14,320),BE,"r",True);y-=24
c.showPage()
page();hdr("PLACES I WORKED WITH (CONT.)");y=1220
for en,ar in CL[24:]:
    txt(70,y,en,"Out300",fitsz(en,"Out300",14,320),IV);txt(W-70,y,ar,"Ar300",fitsz(ar,"Ar300",14,320),BE,"r",True);line(70,y-9,W-70,y-9,.3);y-=30
c.showPage()
# contact
page();txt(W/2,900,"STAY IN TOUCH","Bod",52,IV,"c");txt(W/2,850,"ابقى على تواصل","Ar300",26,BE,"c",True);line(W/2-120,820,W/2+120,820,1)
for i,(a,b) in enumerate([("BASED","Reside in Riyadh"),("PHONE","0538586497"),("EMAIL","neeveenshamleh02@gmail.com")]):
    yy=750-i*70;txt(130,yy,a,"Out400",11,BE,sp=3);txt(W-130,yy,b,"Out300",20,IV,"r");line(130,yy-18,W-130,yy-18,.4)
c.showPage();c.save();print("done")
