"""Build the Chinese mathematical paper on Windows. Run: python build.py
Requires Tectonic, ReportLab, pypdf and the Windows fonts named below.
"""
from pathlib import Path
from io import BytesIO
import subprocess
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
from verify import image_pair

ROOT = Path(__file__).resolve().parent
TMP = ROOT / "tmp" / "pdfs"
OUT = ROOT / "output" / "pdf"
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
for name, file in [("Body", "arial.ttf"), ("Bold", "arialbd.ttf"),
                   ("ZH", "msyh.ttc"), ("ZHB", "msyhbd.ttc")]:
    pdfmetrics.registerFont(TTFont(name, str(Path("C:/Windows/Fonts") / file)))
C = HexColor
ink, teal, rust, slate = map(C, ("#173247","#006D67","#B54424","#4C6270"))
tint, warm, pale, grid = map(C, ("#D8EFE9","#F9E3DA","#F3F6F8","#D4DFE4"))


def text(c,x,y,s,size=10,font="Body",color=ink,align="left"):
    c.setFillColor(color)
    c.setFont(font,size)
    {"left":c.drawString,"right":c.drawRightString,"center":c.drawCentredString}[align](x,y,str(s))


def shape(c, points, edge, fill, width=1.4, dots=False):
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(*points[0])
    for point in points[1:]:
        p.lineTo(*point)
    p.close()
    c.setStrokeColor(edge)
    c.setLineWidth(width)
    if fill:
        c.setFillColor(fill)
    c.drawPath(p,fill=int(bool(fill)),stroke=1)
    if dots:
        c.setFillColor(edge)
        for x,y in points:
            c.circle(x,y,2.2,stroke=0,fill=1)


def diagram():
    a,b = image_pair((1,1,0))
    c = canvas.Canvas(str(TMP / "example.pdf"),pagesize=(480,166))
    c.setTitle("Two planar images in the same coordinates")
    for origin,poly,edge,fill,heading,measure in [
        (118,a,teal,tint,"正象限部分","2"),(362,b,rust,warm,"整个凸体","10")]:
        text(c,origin-91,150,heading,11,"ZHB",edge)
        text(c,origin+87,150,"面积 "+measure,10,"ZH",ink,"right")
        xy = lambda x,y:(origin+x*26,75+y*26)
        for j in range(-2,3):
            c.setStrokeColor(grid if j else C("#91A6B0"))
            c.setLineWidth(.5 if j else .8)
            c.line(*xy(j,-2.35),*xy(j,2.35))
            c.line(*xy(-2.7,j),*xy(2.7,j))
        shape(c,[xy(*p) for p in poly],edge,fill,1.6,False)
        c.setStrokeColor(C("#9DAFB4"))
        c.setLineWidth(.55)
        c.line(*xy(-2.7,0),*xy(2.7,0))
        c.line(*xy(0,-2.35),*xy(0,2.35))
        if origin > 200:
            c.setDash(3,2)
            shape(c,[xy(*p) for p in a],teal,None,1.0,False)
            c.setDash()
        shape(c,[xy(*p) for p in poly],edge,None,1.6,True)
        c.setFillColor(ink)
        c.circle(*xy(0,0),1.6,stroke=0,fill=1)
        for x,y in poly:
            px,py=xy(x,y)
            pos = "right" if x<0 else "left"
            label = "(%d, %d)" % (x,y)
            text(c,px+(-6 if x<0 else 6),py-3+(2 if y>1 else -1),label,8.6,"Body",ink,pos)
        text(c,origin+5,61,"0",8,"Body",slate)
    c.setStrokeColor(grid)
    c.line(240,11,240,160)
    c.save()


def planar():
    c=canvas.Canvas(str(TMP/"cuts.pdf"),pagesize=(480,157))
    c.setTitle("The planar simplex and its restricted differences")
    for x0,w,name,ratio in [(119,(3,3,0),"原点在边中点","5"),(361,(2,2,2),"原点在重心","16/3")]:
        _,r=image_pair(w)
        hexagon=[(6,0),(0,6),(-6,6),(-6,0),(0,-6),(6,-6)]
        # Use the Euclidean metric on the zero-sum plane.
        f=lambda x,y:(x0+(x+y/2)*10.25,88+y*8.877)
        shape(c,[f(*p) for p in hexagon],rust,warm,1.05)
        shape(c,[f(*p) for p in r],teal,tint,1.55,True)
        text(c,x0,83,ratio,15,"Bold",ink,"center")
        text(c,x0,6,name,10.5,"ZH",ink,"center")
    c.setStrokeColor(grid)
    c.line(240,8,240,149)
    c.save()


def paper():
    result = subprocess.run(["tectonic","--outdir",str(TMP),"paper.tex"],cwd=ROOT,
                            stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log = result.stdout.decode("utf-8","replace")
    (TMP/"build.log").write_text(log,encoding="utf-8")
    if result.returncode:
        print(log[-2500:])
        sys.exit(result.returncode)
    for s in log.splitlines():
        if any(key in s.lower() for key in ["overfull","underfull","undefined","missing character"]):
            print(s)
    reader=PdfReader(TMP/"paper.pdf")
    writer=PdfWriter()
    writer.clone_document_from_reader(reader)
    total=len(reader.pages)
    titles=["四维反例","维数分类与投影刻画","置换对称与一般上界","单纯形投影","最小维数与平面公式","有限维精确计算","渐近公式","局部极限估计","验证与文献"]
    for i,page in enumerate(writer.pages):
        w,h=map(float,(page.mediabox.width,page.mediabox.height))
        buf=BytesIO()
        c=canvas.Canvas(buf,pagesize=(w,h))
        c.setStrokeColor(grid)
        c.setLineWidth(.55)
        c.line(60,h-47,w-60,h-47)
        c.line(60,46,w-60,46)
        text(c,60,h-37,"CONVEX GEOMETRY",8.7,"Bold",teal)
        text(c,158,h-37,"/    凸几何",8.8,"ZH",slate)
        text(c,w-60,h-37,"研究手稿     2026.12.21",8.6,"ZH",slate,"right")
        text(c,60,29,"无条件凸体的正象限投影比",8.5,"ZH",slate)
        text(c,w-60,29,"%02d   /   %02d"%(i+1,total),9,"Bold",teal,"right")
        c.save()
        page.merge_page(PdfReader(buf).pages[0])
        if len(titles)==total:
            writer.add_outline_item(titles[i],i)
        print("page %d, text length %d" % (i+1,len(reader.pages[i].extract_text())))
    writer.add_metadata({"/Title":"无条件凸体的正象限投影比",
                         "/Subject":"A counterexample and sharp constants for simplex images",
                         "/Author":"OpenAI Codex | Research draft"})
    writer.write(OUT/"orthant-projections.pdf")


if __name__=="__main__":
    diagram()
    planar()
    paper()
