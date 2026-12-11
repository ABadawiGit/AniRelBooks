import sys
from PIL import Image
b,a,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for n in range(a,c+1,2):
    ims=[Image.open(f'/home/claude/pages/{b}/p-{k-1:03d}.png').convert('RGB').crop((70,90,874,1220)) for k in (n,n+1) if k<=c]
    W=sum(i.width for i in ims)+10;H=max(i.height for i in ims)
    o=Image.new('RGB',(W,H),'white');x=W
    for i in ims: x-=i.width;o.paste(i,(x,0));x-=10
    o=o.resize((int(W*.8),int(H*.8)),Image.LANCZOS);o.save(f'/tmp/pp-{b}-{n}.png')
