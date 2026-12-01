import subprocess
D=0.25;DUR=38.0
segs=[(0.0,16.5,0.0),(2.0,18.5,17.5),(28.0,32.5,34.0)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-1.0}:d=1.0[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',-0.15,.35),('pop',0.15,.4),('impact',0.4,.3),('pop',0.6,.35),('pop',2.85,.3),('pop',3.2,.28),('pop',3.7,.28),('pop',4.55,.28),('pop',5.65,.28),('cash',6.3,.6),('impact',6.3,.35),
 ('whoosh',7.35,.55),('whoosh',7.75,.3),('impact',8.75,.3),('impact',8.95,.25),('impact',9.15,.25),('buzz',8.75,.3),
 ('whoosh',11.4,.55),('whoosh',12.0,.3),('buzz',13.72,.55),('impact',13.72,.45),('whoosh',14.8,.3),('pop',15.12,.3),('pop',15.42,.25),('pop',15.5,.3),('pop',16.1,.25),('impact',16.35,.4),
 ('riser',16.25,.6),('impact',17.25,.85),('whoosh',17.3,.3),('pop',17.6,.35),('pop',19.6,.3),('pop',20.0,.3),('pop',20.45,.35),('ding',20.55,.45),('pop',22.0,.3),('impact',22.1,.3),('pop',25.6,.3),('pop',25.65,.35),('pop',26.85,.35),('cash',26.9,.35),('pop',27.75,.4),('cash',27.95,.3),('pop',28.95,.35),('ding',29.0,.45),('pop',30.95,.35),
 ('whoosh',31.62,.55),('impact',31.95,.35),('pop',32.3,.3),('pop',32.85,.4),('impact',33.1,.35),('pop',33.5,.3),('typing',33.9,.3),('impact',34.2,.5),('pop',34.5,.35),('pop',35.6,.25)]
inp=['-i','vo.mp3','-i','music_arr.wav'];fl=[]
for i,(n,t,v) in enumerate(ev):
    inp+=['-i',n+'.mp3'];ms=max(0,int((t+D)*1000))
    fl.append(f'[{i+2}:a]aresample=44100,volume={v},adelay={ms}|{ms}[e{i}]')
fl.append(f'[0:a]aresample=44100,adelay={int(D*1000)}|{int(D*1000)},highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=6,apad=whole_dur={DUR},asplit=2[vo][sc]')
fl.append('[1:a]volume=VOL[m0]')
fl.append('[m0][sc]sidechaincompress=threshold=0.035:ratio=6:attack=15:release=300[mus]')
fl.append(''.join(f'[e{i}]' for i in range(len(ev)))+f'amix=inputs={len(ev)}:normalize=0[sfx]')
fl.append(f'[vo][mus][sfx]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},alimiter=limit=0.89:level=false[out]')
import sys
subprocess.run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',';'.join(fl).replace('VOL',sys.argv[1]),'-map','[out]','-ar','48000','mix.wav'],check=True)
