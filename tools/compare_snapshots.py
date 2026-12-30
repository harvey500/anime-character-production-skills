"""Fail if changes exceed explicit per-object/per-field allowlist. New/deleted objects
need explicit authorization separately; actions/materials are default protected."""
import json,argparse,sys
from pathlib import Path
def compare(a,b,allow=None):
    allow=allow or {};issues=[];changes={}
    if a.get("incomplete") or b.get("incomplete"):issues.append("snapshot is incomplete")
    if a.get("blender")!=b.get("blender"):issues.append("different Blender versions")
    for n in sorted(set(a["objects"])|set(b["objects"])):
        x,y=a["objects"].get(n),b["objects"].get(n)
        if x is None or y is None:
            kind="added" if x is None else "removed";changes[n]=[kind]
            if kind not in allow.get(n,[]):issues.append(f"{n}: {kind} not authorized")
            continue
        diff=[k for k in sorted(set(x)|set(y)) if x.get(k)!=y.get(k)]
        if diff:
            changes[n]=diff
            unauthorized=set(diff)-set(allow.get(n,[]))
            if unauthorized:issues.append(f"{n}: {sorted(unauthorized)}")
    for k in ("actions","materials","scene_camera"):
        if a.get(k)!=b.get(k) and k not in allow.get("$scene",[]):issues.append(f"{k} changed")
    return {"passed":not issues,"changes":changes,"violations":issues,"limitations":a.get("limitations",[])}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("before");p.add_argument("after");p.add_argument("--allow");p.add_argument("--output",required=True);z=p.parse_args()
    load=lambda p:json.loads(Path(p).read_text(encoding="utf8"));r=compare(load(z.before),load(z.after),load(z.allow) if z.allow else None)
    with Path(z.output).open("x",encoding="utf8") as f:json.dump(r,f,indent=2,ensure_ascii=False)
    print(json.dumps(r,ensure_ascii=False));sys.exit(0 if r["passed"] else 2)
