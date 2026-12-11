# Usage: python3 -I analyze.py <pages_dir> <out_json>
import sys,json,glob,numpy as np
from PIL import Image
import pytesseract
src,out=sys.argv[1],sys.argv[2]
res={}
def runs(mask1d,gap):
    idx=np.where(mask1d)[0]
    if not len(idx):return []
    segs=[[idx[0],idx[0]]]
    for i in idx[1:]:
        if i-segs[-1][1]<=gap: segs[-1][1]=i
        else: segs.append([i,i])
    return segs
for f in sorted(glob.glob(src+'/p-*.png')):
    n=int(f[-7:-4])+1
    im=Image.open(f).convert('RGB');a=np.array(im).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    dark=(r+g+b)<430
    blue=dark&(b>r+25)
    brown=dark&(r>b+35)&(r>g+8)
    H,W=dark.shape
    # ignore page frame lines: rows where dark spans >70% width thinly
    rows=dark[:,60:W-60].sum(1)
    lines=[]
    for y0,y1 in runs(rows>0,3):
        if y1-y0<6:
            # tiny: rule line or diacritic; rule lines are very wide
            if dark[y0:y1+1].sum()>W*0.5: continue
        lines.append([y0,y1])
    # merge thin rows (diacritics) into next/prev
    merged=[]
    for l in lines:
        if merged and (l[0]-merged[-1][1]<=6 or (l[1]-l[0]<12 and l[0]-merged[-1][1]<14)):
            merged[-1][1]=l[1]
        else: merged.append(l)
    # merge a small row into following line
    out_lines=[]
    i=0
    while i<len(merged):
        l=merged[i]
        if l[1]-l[0]<12 and i+1<len(merged) and merged[i+1][0]-l[1]<16:
            merged[i+1][0]=l[0];i+=1;continue
        out_lines.append(l);i+=1
    page=[]
    for y0,y1 in out_lines:
        y0=max(0,y0-3);y1=min(H-1,y1+3)
        d=dark[y0:y1+1];bl=blue[y0:y1+1];br=brown[y0:y1+1]
        if d.sum()<30: continue
        cols=np.where(d.any(0))[0]
        x0,x1=int(cols.min()),int(cols.max())
        # skip wide rule lines
        if (y1-y0)<10 and (x1-x0)>W*0.6: continue
        kind='body'
        if br.sum()>0.5*d.sum(): kind='head'
        vsegs=[[int(s),int(e)] for s,e in runs(bl.any(0),28) if bl[:,s:e+1].sum()>40]
        # OCR non-blue parts
        sub=a[y0:y1+1].copy()
        sub[bl]=[246,240,226]
        def ocr(xa,xb):
            if xb-xa<12: return ''
            crop=Image.fromarray(sub[:,max(0,xa):xb].astype('uint8'))
            if not (dark[y0:y1+1,max(0,xa):xb]&~bl[:, max(0,xa):xb]).sum()>20: return ''
            crop=crop.resize((crop.width*2,crop.height*2),Image.LANCZOS)
            return pytesseract.image_to_string(crop,lang='ara',config='--psm 7').strip()
        parts=[]
        edges=[x1+1]+[v for s in sorted(vsegs,key=lambda s:-s[0]) for v in (s[1]+1,s[0])]+[x0]
        # build RTL sequence: text(right of first verse) , verse, text, ...
        segs_sorted=sorted(vsegs,key=lambda s:-s[0])
        cur=x1+1
        for s in segs_sorted:
            t=ocr(s[1]+1,cur)
            if t: parts.append({'t':t})
            parts.append({'v':[s[0],s[1]]})
            cur=s[0]
        t=ocr(x0,cur)
        if t: parts.append({'t':t})
        page.append({'y':[int(y0),int(y1)],'x':[x0,x1],'k':kind,'p':parts})
    res[n]=page
    print(n,len(page),file=sys.stderr)
json.dump(res,open(out,'w'),ensure_ascii=False)
