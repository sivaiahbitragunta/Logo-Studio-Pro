import argparse,hashlib,io,json,zipfile
from pathlib import PurePosixPath
from PIL import Image
from export import VARIANTS,SIZES
p=argparse.ArgumentParser(); p.add_argument("zip"); a=p.parse_args()
with zipfile.ZipFile(a.zip) as z:
    names=z.namelist()
    if len(names)!=len(set(names)) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names): raise ValueError("Unsafe archive")
    if z.testzip(): raise ValueError("Corrupt ZIP")
    m=json.loads(z.read("manifest.json")); entries={x["path"]:x for x in m["files"]}
    if set(entries)!=set(names)-{"manifest.json"}: raise ValueError("Manifest mismatch")
    for n,e in entries.items():
        raw=z.read(n)
        if len(raw)!=e["bytes"] or hashlib.sha256(raw).hexdigest()!=e["sha256"]: raise ValueError("Hash mismatch "+n)
    for var in VARIANTS:
        for bg in ("transparent","white","dark","brand"):
            base=f"logos/{var}/{bg}/logo"
            for ext in ("svg","pdf"): z.getinfo(base+"."+ext)
            for size in SIZES:
                for ext in ("png","webp"):
                    with Image.open(io.BytesIO(z.read(base+f"-{size}."+ext))) as im:
                        im.load()
                        if max(im.size)!=size: raise ValueError("Size mismatch")
                        if bg=="transparent" and im.convert("RGBA").getchannel("A").getextrema()[0]!=0: raise ValueError("Transparency mismatch")
    for n in ("favicon/favicon.ico","guidelines/brand-guide.pdf","guidelines/brand-guide.md","previews/contact-sheet.png","review.json","brand.json"): z.getinfo(n)
    print(f"PASS: {len(names)} files; archive, hashes, sizes and transparency verified. Creative/legal checks remain separate.")
