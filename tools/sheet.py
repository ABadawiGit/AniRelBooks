import json,sys
from PIL import Image,ImageDraw,ImageFont
vd=sys.argv[1];m=json.load(open(vd+'/verses.json'))['v'];pages=[int(x) for x in sys.argv[2].split(',')];out=sys.argv[3]
ids=[k for k in m if m[k]['p'] in pages];ids.sort(key=lambda k:(int(k.split('.')[0]),int(k.split('.')[1])))
W=1500;rows=[]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
for k in ids:
    v=m[k];sp=Image.open(f"{vd}/{v['p']:03d}.webp");c=sp.crop((0,v['y'],v['w'],v['y']+v['h']))
    sc=min(1,(W-120)/c.width);c=c.resize((max(1,int(c.width*sc)),max(1,int(c.height*sc))))
    rows.append((k,c))
H=sum(c.height+6 for _,c in rows);img=Image.new('RGB',(W,H),(250,248,240));d=ImageDraw.Draw(img);y=0
for k,c in rows:
    bg=Image.new('RGB',c.size,(20,40,110));img.paste(bg,(W-c.width-10,y),mask=c.split()[3]);d.text((5,y+10),k,fill=(200,0,0),font=font);y+=c.height+6
img.save(out)
print(len(rows),H)
