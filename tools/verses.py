# Build per-page verse sprites + word map at a FIXED scale (S sprite px per source px).
# Usage: python3 -I verses.py <pages_dir> <analysis_json> <out_dir>
import sys,json,os,numpy as np
from PIL import Image
src,anl,outd=sys.argv[1:4];S=2
d=json.load(open(anl));os.makedirs(outd,exist_ok=True)
meta={};pages={}
def bands(prof,gap=5,minh=12):
    idx=np.where(prof)[0]
    if not len(idx):return []
    b=[[idx[0],idx[0]]]
    for i in idx[1:]:
        if i-b[-1][1]<=gap: b[-1][1]=i
        else: b.append([i,i])
    # merge tiny bands (diacritics) into nearest
    out=[]
    for x in b:
        if out and (x[1]-x[0]<minh or out[-1][1]-out[-1][0]<minh): out[-1][1]=x[1]
        else: out.append(x)
    return out
for n in sorted(d,key=int):
    im=np.array(Image.open(f'{src}/p-{int(n)-1:03d}.png').convert('RGB')).astype(float)
    k=0
    for l in d[n]:
        y0,y1=l['y']
        for p in l['p']:
            if 'v' not in p: continue
            x0,x1=p['v'];x0=max(0,x0-3);x1=min(im.shape[1]-1,x1+3)
            c=im[y0:y1+1,x0:x1+1];r,g,b=c[...,0],c[...,1],c[...,2]
            lum=0.3*r+0.59*g+0.11*b
            alpha=np.clip((235-lum)/(235-70),0,1)*(b>r+4)
            bs=bands((alpha>0.25).any(1))
            for bb in bs:
                a0=max(0,bb[0]-6);a1=min(c.shape[0]-1,bb[1]+6)
                al=alpha[a0:a1+1]
                cols=np.where((al>0.15).any(0))[0]
                if not len(cols): continue
                al=al[:,max(0,cols[0]-2):cols[-1]+3]
                A=np.array(Image.fromarray((al*255).astype('uint8')).resize((al.shape[1]*S,al.shape[0]*S),Image.LANCZOS))
                ink=(A>40).any(0);idx=np.where(ink)[0];words=[]
                st=pr=idx[0]
                for i in idx[1:]:
                    if i-pr>11: words.append([int(st),int(pr),int(i-pr)]);st=i
                    pr=i
                words.append([int(st),int(pr),0])
                ws=words[::-1];k+=1;vid=f'{n}.{k}'
                meta[vid]={'p':int(n),'w':int(A.shape[1]),'h':int(A.shape[0]),'words':[[w[0],w[1],1 if (j+1<len(ws) and ws[j+1][2]>=15) else 0] for j,w in enumerate(ws)]}
                pages.setdefault(n,[]).append((vid,A))
for n,lst in pages.items():
    SW=max(a.shape[1] for _,a in lst);SH=sum(a.shape[0] for _,a in lst)
    sp=np.zeros((SH,SW),'uint8');y=0
    for vid,a in lst:
        sp[y:y+a.shape[0],:a.shape[1]]=a;meta[vid].update(y=y,sw=SW,sh=SH);y+=a.shape[0]
    img=Image.new('RGBA',(SW,SH),(255,255,255,0));img.putalpha(Image.fromarray(sp))
    img.save(f'{outd}/{int(n):03d}.webp','WEBP',quality=88,alpha_quality=90,method=6)
json.dump({'s':S,'v':meta},open(f'{outd}/verses.json','w'))
print(len(meta),len(pages))
