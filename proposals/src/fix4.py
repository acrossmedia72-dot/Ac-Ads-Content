import pikepdf,re,sys,colorsys
sys.path.insert(0,'.')
BLUE_H=226/360
def mapc(r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r,g,b); hd=h*360
    if s<0.18:
        if v<0.25: s2=min(.55,s*2.2+0.25); v2=v*1.05
        else: s2=s*0.6; v2=v
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    if 15<=hd<=70:
        v2=min(1.0,v*1.22+0.04); s2=min(1.0,s*1.05+0.12)
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    return (r,g,b)
p=pikepdf.open(sys.argv[1])
n=0
for o in p.objects:
    if isinstance(o,pikepdf.Stream) and o.get('/FunctionType')==4:
        s=o.read_bytes().decode()
        m=re.search(r'pop (\S+) (\S+) (\S+) (\S+) 0\}',s)
        if not m: continue
        r,g,b,a=map(float,m.groups())
        if a<=0: continue
        R,G,B=mapc(r/a,g/a,b/a); new=[R*a,G*a,B*a]
        L=re.search(r'dup \.(\d+) le \{',s); L=float('.'+L.group(1))
        old=m.groups()[:3]
        s=s.replace(m.group(0),f'pop {new[0]:.4f} {new[1]:.4f} {new[2]:.4f} {m.group(4)} 0}}')
        for ov,nv in zip(old,new):
            s=re.sub(r'-[\d.]+ mul '+re.escape(ov)+' add', f'-{nv/L:.9f} mul {nv:.4f} add', s)
        o.write(s.encode()); n+=1
p.save(sys.argv[2]); print('fixed',n)
