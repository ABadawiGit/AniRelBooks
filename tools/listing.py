import json,sys
d=json.load(open(sys.argv[1]));a,b=int(sys.argv[2]),int(sys.argv[3])
for n in range(a,b+1):
    print(f'=== img {n} (printed {n-3})');k=0
    for l in d[str(n)]:
        out=[]
        for p in l['p']:
            if 'v' in p: k+=1;out.append(f'{{v:{n}.{k}}}')
            else: out.append(p['t'])
        s=' '.join(out).strip()
        if s: print(('H ' if l['k']=='head' else '  ')+s)
