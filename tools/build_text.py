# Usage: python3 -I build_text.py <book_dir>   (reads text.src + v/verses.json, writes text.json)
import sys,json,re
bd=sys.argv[1]
vm=json.load(open(bd+'/v/verses.json'))['v']
used={}
def inline(s):
    out=[];pos=0
    for m in re.finditer(r'\{v:([0-9.]+)\}|⟵|\*\*(.+?)\*\*',s):
        if m.start()>pos: out.append(s[pos:m.start()])
        if m.group(1):
            vid=m.group(1)
            if vid not in vm: raise SystemExit('missing verse '+vid)
            v=vm[vid];ws=v['words'];segs=[]
            for j,(a,b,brk) in enumerate(ws):
                left=ws[j+1][1]+1 if j+1<len(ws) else a   # include the gap to the next (left) word
                segs.append([left,b,brk])
            used[vid]={'p':v['p'],'y':v['y'],'h':v['h'],'sw':v['sw'],'sh':v['sh'],'s':segs}
            out.append({'v':vid})
        elif m.group(0)=='⟵': out.append({'a':1})
        else: out.append({'b':m.group(2)})
        pos=m.end()
    if pos<len(s): out.append(s[pos:])
    return out
chapters=[];cur=None
for raw in open(bd+'/text.src',encoding='utf-8'):
    line=raw.rstrip('\n')
    if not line.strip() or line.startswith('# '): continue
    tag,_,rest=line.partition(' ')
    if tag=='ch':
        n,_,title=rest.partition('|');cur={'n':int(n),'title':title,'blocks':[]};chapters.append(cur);continue
    B=cur['blocks']
    if tag in('##','###','p','q','li','h3x'): B.append({'t':{'##':'h2','###':'h3','h3x':'h3'}.get(tag,tag),'x':inline(rest)})
    elif tag=='n': B.append({'t':'n','x':inline(rest)})
    elif tag=='/n': B.append({'t':'/n'})
    elif tag=='fig': B.append({'t':'fig','id':rest.strip()})
    elif tag=='pg': B.append({'t':'pg','n':int(rest)})
    elif tag=='end': B.append({'t':'end'})
    else: raise SystemExit('bad line: '+line)
json.dump({'chapters':chapters,'verses':used},open(bd+'/text.json','w'),ensure_ascii=False,separators=(',',':'))
print('chapters',len(chapters),'blocks',sum(len(c['blocks']) for c in chapters),'verses',len(used))
