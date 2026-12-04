import argparse, hashlib, io, json, math, re, tempfile, zipfile
from pathlib import Path
from defusedxml import ElementTree as ET
import xml.etree.ElementTree as XML
import cairosvg
from PIL import Image, ImageDraw
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape
NS="http://www.w3.org/2000/svg"
XML.register_namespace("",NS)
VARIANTS="primary horizontal stacked icon-only monochrome-black monochrome-white inverted responsive".split()
SIZES=(512,1024,2048,4096)
ALLOWED={"svg","g","path","rect","circle","ellipse","line","polyline","polygon","defs","linearGradient","radialGradient","stop","clipPath","mask","title","desc","use"}
def parse(path):
    data=path.read_bytes()
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper(): raise ValueError("Unsafe XML")
    r=ET.fromstring(data)
    if r.tag!="{"+NS+"}svg": raise ValueError("SVG root required")
    v=list(map(float,re.split(r"[ ,]+",r.attrib["viewBox"].strip())))
    if len(v)!=4 or not all(map(math.isfinite,v)) or min(v[2:])<=0: raise ValueError("Invalid viewBox")
    for e in r.iter():
        if e.tag.split("}")[-1] not in ALLOWED: raise ValueError("Unsupported/nonvector element "+e.tag)
        for k,val in e.attrib.items():
            key=k.split("}")[-1].lower()
            if key.startswith("on") or key=="style" or (key=="href" and not val.startswith("#")): raise ValueError("Unsafe attribute")
            if re.search(r"url\s*\(",val,re.I) and not re.fullmatch(r"url\(#[A-Za-z0-9_.:-]+\)",val): raise ValueError("External URL")
    return r,v
def render_svg(path,bg):
    r,v=parse(path)
    r.set("width",str(v[2])); r.set("height",str(v[3]))
    if bg:
        r.insert(0,XML.Element("{"+NS+"}rect",dict(x=str(v[0]),y=str(v[1]),width=str(v[2]),height=str(v[3]),fill=bg)))
    return XML.tostring(r,encoding="utf-8"),v
def png(data,v,n):
    w,h=[max(1,round(n*x/max(v[2:]))) for x in v[2:]]
    return cairosvg.svg2png(bytestring=data,output_width=w,output_height=h)
def main():
    p=argparse.ArgumentParser(); p.add_argument("project",type=Path); p.add_argument("output",type=Path); a=p.parse_args()
    b=json.loads((a.project/"brand.json").read_text()); review=json.loads((a.project/"review.json").read_text())
    for k in ("name","industry","palette","typography","rationale","usage","fonts"):
        if k not in b: raise ValueError("Missing brand field "+k)
    for k in ("visual","spelling","font_license","small_size","contrast","similarity","language"):
        c=review["checks"][k]
        if c["status"] not in ("passed","pending","failed","not_applicable"): raise ValueError("Invalid review status")
        if c["status"]=="failed": raise ValueError("Resolve failed review: "+k)
    backgrounds={"transparent":None,"white":"#FFFFFF","dark":b["palette"]["dark"],"brand":b["palette"]["primary"]}
    for color in backgrounds.values():
        if color and not re.fullmatch(r"#[0-9A-Fa-f]{6}",color): raise ValueError("Invalid HEX")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        def write(name,data):
            f=d/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(data)
        sheet=Image.new("RGB",(1000, len(VARIANTS)*150),"#eeeeee"); draw=ImageDraw.Draw(sheet)
        for i,var in enumerate(VARIANTS):
            source=a.project/"variants"/(var+".svg")
            write("source/"+source.name,source.read_bytes())
            for j,(label,bg) in enumerate(backgrounds.items()):
                override=source.with_name(var+"."+label+".svg")
                selected=override if override.exists() else source
                if override.exists(): write("source/"+override.name,override.read_bytes())
                data,v=render_svg(selected,bg); base=f"logos/{var}/{label}/logo"
                write(base+".svg",data); write(base+".pdf",cairosvg.svg2pdf(bytestring=data))
                for n in SIZES:
                    raw=png(data,v,n); im=Image.open(io.BytesIO(raw)).convert("RGBA")
                    if label=="transparent" and (im.getchannel("A").getextrema()[0]!=0 or im.getchannel("A").getextrema()[1]==0): raise ValueError("Missing transparency or artwork: "+var)
                    write(base+f"-{n}.png",raw)
                    buf=io.BytesIO(); im.save(buf,format="WEBP",lossless=True); write(base+f"-{n}.webp",buf.getvalue())
                    if n==512:
                        im.thumbnail((225,110)); x=j*250+(250-im.width)//2; y=i*150+25
                        sheet.paste(im,(x,y),im); draw.text((j*250+5,i*150+5),var+" / "+label,fill="black")
        buf=io.BytesIO(); sheet.save(buf,format="PNG"); write("previews/contact-sheet.png",buf.getvalue())
        data,v=render_svg(a.project/"variants/icon-only.svg",None)
        im=Image.open(io.BytesIO(png(data,v,256))).convert("RGBA")
        square=Image.new("RGBA",(256,256)); square.paste(im,((256-im.width)//2,(256-im.height)//2))
        buf=io.BytesIO(); square.save(buf,format="ICO",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]); write("favicon/favicon.ico",buf.getvalue())
        write("brand.json",json.dumps(b,ensure_ascii=False,indent=2).encode()); write("review.json",json.dumps(review,ensure_ascii=False,indent=2).encode())
        # Built-in PDF fonts are Latin-oriented; preserve complete Unicode guide in Markdown.
        guide="# Brand guidelines\n\n"+"\n\n".join(f"## {k}\n{json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v}" for k,v in b.items())
        write("guidelines/brand-guide.md",guide.encode())
        styles=getSampleStyleSheet(); story=[Paragraph("Brand identity guidelines",styles["Title"])]
        for k,val in b.items():
            s=val if isinstance(val,str) else json.dumps(val,ensure_ascii=False)
            s=s.encode("latin-1","replace").decode("latin-1")
            story.extend([Paragraph(escape(k.title()),styles["Heading2"]),Paragraph(escape(s),styles["BodyText"]),Spacer(1,8)])
        story.append(Paragraph("For full Unicode text, see the accompanying Markdown guide. Review status is recorded separately.",styles["BodyText"]))
        SimpleDocTemplate(str(d/"guidelines/brand-guide.pdf")).build(story)
        extras=a.project/"extras"
        if extras.exists():
            for f in extras.rglob("*"):
                if f.is_file() and not f.is_symlink(): write("extras/"+f.relative_to(extras).as_posix(),f.read_bytes())
        files=sorted(f for f in d.rglob("*") if f.is_file())
        manifest={"version":1,"files":[{"path":f.relative_to(d).as_posix(),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]}
        write("manifest.json",json.dumps(manifest,indent=2).encode())
        temp=a.output.with_suffix(".tmp")
        with zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as z:
            for f in sorted(d.rglob("*")):
                if f.is_file(): z.write(f,f.relative_to(d).as_posix())
        temp.replace(a.output)
    print(a.output)
if __name__=="__main__": main()
