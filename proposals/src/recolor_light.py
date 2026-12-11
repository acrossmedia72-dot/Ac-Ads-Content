import pikepdf,re,colorsys,sys,io
import numpy as np
from PIL import Image
from pikepdf import PdfImage
SRC,DST=sys.argv[1],sys.argv[2]
BLUE_H=226/360
KEEP={(929,1000),(2880,1554),(2880,1368),(780,1688)}
def mapc(r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r,g,b)
    hd=h*360
    if s<0.18:
        v2=1-0.93*v; s2=min(0.35,s*0.8+0.03+0.30*(1-v2))
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    if 15<=hd<=70 and v<0.35:
        v2=1-0.25*v; s2=min(0.14,0.05+0.25*v)
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    if 15<=hd<=70:
        v2=min(.95,max(.55,1.25-0.6*v)); s2=min(1.0,0.55+s*0.4)
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    return (r,g,b)
def mapc_dark(r,g,b):
    h,s,v=colorsys.rgb_to_hsv(r,g,b)
    hd=h*360
    if s<0.18:                       # warm neutrals / blacks / whites -> cool navy neutrals
        if v<0.25: s2=min(.55,s*2.2+0.25); v2=v*1.05
        else: s2=s*0.6; v2=v
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    if 15<=hd<=70:                   # gold -> electric blue
        v2=min(1.0,v*1.22+0.04); s2=min(1.0,s*1.05+0.12)
        return colorsys.hsv_to_rgb(BLUE_H,s2,v2)
    return (r,g,b)
def mapcs(vals):
    if len(vals)==3: return list(mapc(*vals))
    if len(vals)==1: return list(mapc(vals[0],vals[0],vals[0]))
    return vals
NUM=rb'(-?[\d]*\.?[\d]+)'
def fix_stream(data):
    def rep3(m):
        r,g,b=[float(x) for x in m.group(1,2,3)];nr,ng,nb=mapc(r,g,b)
        return b'%.4f %.4f %.4f %s'%(nr,ng,nb,m.group(4))
    data=re.sub(NUM+rb'\s+'+NUM+rb'\s+'+NUM+rb'\s+(rg|RG|sc|SC|scn|SCN)\b',rep3,data)
    def rep1(m):
        v=float(m.group(1));nr,ng,nb=mapc(v,v,v);op=b'rg' if m.group(2)==b'g' else b'RG'
        return b'%.4f %.4f %.4f %s'%(nr,ng,nb,op)
    data=re.sub(rb'(?<![\w.])'+NUM+rb'\s+(g|G)\b',rep1,data)
    return data
seen=set()
def fix_func(f):
    if not isinstance(f,pikepdf.Dictionary) and not isinstance(f,pikepdf.Stream): return
    if f.objgen!=(0,0):
        if f.objgen in seen: return
        seen.add(f.objgen)
    t=int(f.get('/FunctionType',-1))
    if t==2:
        for k in ('/C0','/C1'):
            if k in f: f[k]=pikepdf.Array(mapcs([float(x) for x in f[k]]))
        if '/C0' not in f: f['/C0']=pikepdf.Array(mapcs([0.0,0.0,0.0]))
        if '/C1' not in f: f['/C1']=pikepdf.Array(mapcs([1.0,1.0,1.0]))
    elif t==3:
        for sub in f.Functions: fix_func(sub)
    elif t==0:
        raw=f.read_bytes();n=len(raw)
        if int(f.BitsPerSample)==8 and len(f.Range)==6:
            a=np.frombuffer(raw,np.uint8).reshape(-1,3)/255.0
            out=np.array([mapc(*p) for p in a])
            f.write((np.clip(out,0,1)*255).astype(np.uint8).tobytes())
def fix_shading(sh):
    if sh.objgen!=(0,0) and ('sh',sh.objgen) in seen: return
    seen.add(('sh',sh.objgen))
    if '/Function' in sh:
        fn=sh.Function
        if isinstance(fn,pikepdf.Array):
            for x in fn: fix_func(x)
        else: fix_func(fn)
def recolor_image(xo):
    if (int(xo.Width),int(xo.Height)) in KEEP: print('kept',xo.Width,xo.Height); return
    try: pim=PdfImage(xo); im=pim.as_pil_image()
    except Exception as e: print('skip img',e); return
    mode=im.mode
    if mode not in ('RGB','RGBA','L'): im=im.convert('RGB')
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255.0
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=a.max(-1);mn=a.min(-1);v=mx;d=mx-mn;s=np.where(mx>0,d/np.maximum(mx,1e-6),0)
    h=np.zeros_like(mx)
    m=d>1e-6
    rc=np.where(m,(mx-r)/np.maximum(d,1e-6),0);gc=np.where(m,(mx-g)/np.maximum(d,1e-6),0);bc=np.where(m,(mx-b)/np.maximum(d,1e-6),0)
    h=np.where(r==mx,bc-gc,np.where(g==mx,2.0+rc-bc,4.0+gc-rc));h=(h/6.0)%1.0;h=np.where(m,h,0)
    hd=h*360
    neutral=s<0.18;gold=(~neutral)&(hd>=15)&(hd<=70)
    LOGO=(int(xo.Width),int(xo.Height))==(929,1000)
    if not LOGO:
        v2n=1-0.93*v; s2n=np.minimum(.35,s*.8+.03+.30*(1-v2n))
        dk=v<0.35
        v2g=np.where(dk,1-0.25*v,np.clip(1.25-0.6*v,.55,.95)); s2g=np.where(dk,np.minimum(.14,.05+.25*v),np.minimum(1,.55+s*.4))
        s2=np.where(neutral,s2n,np.where(gold,s2g,s)); v2=np.where(neutral,v2n,np.where(gold,v2g,v))
    else: s2=None
    if LOGO: s2=np.where(neutral,np.where(v<0.25,np.minimum(.55,s*2.2+.25),s*.6),np.where(gold,np.minimum(1,s*1.05+.12),s))
    if LOGO: v2=np.where(neutral,np.where(v<0.25,v*1.05,v),np.where(gold,np.minimum(1,v*1.22+.04),v))
    h2=np.where(neutral|gold,BLUE_H,h)
    # hsv->rgb
    i=np.floor(h2*6).astype(int)%6;f=h2*6-np.floor(h2*6);p=v2*(1-s2);q=v2*(1-f*s2);t=v2*(1-(1-f)*s2)
    R=np.choose(i,[v2,q,p,p,t,v2]);G=np.choose(i,[t,v2,v2,q,p,p]);B=np.choose(i,[p,p,t,v2,v2,q])
    out=(np.clip(np.stack([R,G,B],-1),0,1)*255).astype(np.uint8)
    new=Image.fromarray(out,'RGB')
    xo.write(zlib_compress(new.tobytes()),filter=pikepdf.Name('/FlateDecode'))
    xo.ColorSpace=pikepdf.Name('/DeviceRGB');xo.BitsPerComponent=8
    for k in ('/DecodeParms','/Decode'):
        if k in xo: del xo[k]
    print('recolored img',im.size)
import zlib
def zlib_compress(b): return zlib.compress(b,9)
def walk_resources(res):
    if res is None: return
    for k,sh in (res.get('/Shading') or {}).items(): fix_shading(sh)
    for k,pat in (res.get('/Pattern') or {}).items():
        if pat.objgen in seen: continue
        seen.add(pat.objgen)
        if '/Shading' in pat: fix_shading(pat.Shading)
        if isinstance(pat,pikepdf.Stream):
            pat.write(fix_stream(pat.read_bytes()))
            walk_resources(pat.get('/Resources'))
    for k,xo in (res.get('/XObject') or {}).items():
        if xo.objgen in seen: continue
        seen.add(xo.objgen)
        if xo.get('/Subtype')=='/Image': recolor_image(xo)
        elif xo.get('/Subtype')=='/Form':
            xo.write(fix_stream(xo.read_bytes())); walk_resources(xo.get('/Resources'))
    for k,gs in (res.get('/ExtGState') or {}).items():
        if '/SMask' in gs and isinstance(gs.SMask,pikepdf.Dictionary) and '/G' in gs.SMask:
            pass  # soft masks are luminosity alpha: keep untouched
pdf=pikepdf.open(SRC)
for page in pdf.pages:
    cs=page.Contents
    streams=list(cs) if isinstance(cs,pikepdf.Array) else [cs]
    for st in streams: st.write(fix_stream(st.read_bytes()))
    walk_resources(page.Resources)
pdf.docinfo['/Title']='Charter Premium Attendance App Proposal'
pdf.save(DST)
print('saved')
