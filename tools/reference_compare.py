"""Strict reference/candidate image comparison. No hidden nonuniform stretching.
Optional named P0 regions in the original aligned pixel coordinate system."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

def metrics(x,y):
    if x.shape!=y.shape or min(x.shape[:2])<2:raise ValueError("unaligned or too small")
    mae=float(np.abs(x-y).mean())
    def edge(i):
        g=i@np.array([.2126,.7152,.0722]);return np.hypot(*np.gradient(g))
    return {"rgb_mae":mae,"edge_gradient_mae":float(np.abs(edge(x)-edge(y)).mean())}
def run(ref,candidate,output,regions=None):
    x=Image.open(ref).convert("RGB");y=Image.open(candidate).convert("RGB")
    if x.size!=y.size:raise ValueError("camera panels must be aligned to equal dimensions; do not stretch image to match")
    w,h=x.size;X=np.asarray(x,dtype=np.float32)/255.;Y=np.asarray(y,dtype=np.float32)/255.
    result={"scope":"Aligned views and pixels only; framing, lighting, pose affect metrics; not aesthetic approval.","size":[w,h],"whole":metrics(X,Y),"regions":{}}
    regions=regions or {}
    for name,box in regions.items():
        if len(box)!=4 or any(type(i) is not int for i in box):raise ValueError("region requires integer x0,y0,x1,y1")
        a,b,c,d=box
        if not 0<=a<c<=w or not 0<=b<d<=h:raise ValueError(f"bad region {name}")
        result["regions"][name]=metrics(X[b:d,a:c],Y[b:d,a:c])
    heat=np.abs(X-Y).mean(axis=-1);rgb=np.stack([np.minimum(1,heat*2.4),heat*.7,heat*.3],axis=-1)
    sheet=Image.new("RGB",(w*3,h+32),(30,34,43));draw=ImageDraw.Draw(sheet)
    for i,(im,title) in enumerate([(x,"REFERENCE"),(y,"CANDIDATE"),(Image.fromarray((rgb*255).astype(np.uint8)),"ABSOLUTE PIXEL DIFFERENCE")]):
        sheet.paste(im,(i*w,32));draw.text((i*w+8,8),title,fill="white")
    out=Path(output);out.mkdir(parents=True,exist_ok=False);sheet.save(out/"comparison.png")
    (out/"metrics.json").write_text(json.dumps(result,indent=2),encoding="utf8");return result
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("reference");p.add_argument("candidate");p.add_argument("--output",required=True);p.add_argument("--regions",help="JSON mapping of label to [x0,y0,x1,y1]");a=p.parse_args()
    print(json.dumps(run(a.reference,a.candidate,a.output,json.loads(Path(a.regions).read_text()) if a.regions else None),indent=2))
