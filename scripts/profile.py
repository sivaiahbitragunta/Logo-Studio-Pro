import argparse,json,re
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("action",choices=["save","load","list"])
p.add_argument("name",nargs="?")
p.add_argument("--file",type=Path)
p.add_argument("--directory",type=Path,default=Path.home()/".logo-studio-pro"/"profiles")
p.add_argument("--overwrite",action="store_true")
a=p.parse_args(); a.directory.mkdir(parents=True,exist_ok=True)
if a.action=="list":
    print("\n".join(x.stem for x in sorted(a.directory.glob("*.json"))))
else:
    if not a.name or not re.fullmatch(r"[A-Za-z0-9_-]+",a.name): p.error("Use a safe profile ID")
    f=a.directory/(a.name+".json")
    if a.action=="load": print(f.read_text())
    else:
        if not a.file: p.error("--file required")
        if f.exists() and not a.overwrite: p.error("Profile exists; explicit --overwrite required")
        data=json.loads(a.file.read_text()); f.write_text(json.dumps(data,ensure_ascii=False,indent=2))
        print(f)
