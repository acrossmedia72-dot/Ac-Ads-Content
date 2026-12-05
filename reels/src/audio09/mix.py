import subprocess,sys
D=0.4;DUR=37.0
# different arrangement from reel 7: open on the gritty lead section
segs=[(18.0,26.0,0.0),(8.0,18.0,8.0),(16.0,28.0,18.0),(22.0,32.0,30.0)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-0.8}:d=0.8[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',0.0,.3),('impact',0.4,.35),('shimmer',0.5,.35),('impact',1.0,.3),('impact',1.7,.3),('impact',4.25,.35),('pop',3.2,.28),('pop',3.8,.28),('pop',5.6,.28),('cash',6.8,.6),('impact',6.8,.35),
 ('whoosh',7.15,.55),('ding',9.0,.3),('ding',9.2,.25),('ding',9.4,.25),('ding',9.6,.25),('ding',9.8,.22),('ding',10.0,.22),('ding',10.2,.2),('impact',10.1,.35),
 ('whoosh',11.65,.55),('whoosh',12.0,.3),('pop',12.6,.3),('shimmer',13.24,.5),('whoosh',14.55,.3),('pop',14.9,.3),('pop',15.05,.3),('buzz',16.32,.55),('impact',16.4,.45),
 ('riser',16.6,.55),('impact',17.6,.85),('whoosh',17.62,.35),('pop',17.85,.35),('shimmer',18.75,.35),('pop',20.3,.3),('pop',20.95,.35),('pop',22.85,.3),('pop',23.3,.3),('pop',23.95,.35),('ding',24.35,.45),('shimmer',24.4,.35),('ding',26.45,.4),('pop',27.1,.25),('pop',27.7,.25),('pop',28.3,.25),('pop',28.9,.25),('pop',29.5,.25),('cash',29.72,.4),
 ('whoosh',30.65,.55),('impact',30.95,.4),('pop',31.55,.3),('pop',31.9,.4),('impact',32.45,.35),('pop',32.5,.3),('typing',33.2,.3),('impact',33.2,.55),('shimmer',33.25,.35),('pop',33.65,.35),('pop',34.3,.25)]
inp=['-i','vo.mp3','-i','music_arr.wav'];fl=[]
for i,(n,t,v) in enumerate(ev):
    inp+=['-i',n+'.mp3'];ms=max(0,int((t+D)*1000))
    fl.append(f'[{i+2}:a]aresample=44100,volume={v},adelay={ms}|{ms}[e{i}]')
fl.append(f'[0:a]aresample=44100,adelay={int(D*1000)}|{int(D*1000)},highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=6,apad=whole_dur={DUR},asplit=2[vo][sc]')
fl.append(f'[1:a]volume={sys.argv[1]}[m0]')
fl.append('[m0][sc]sidechaincompress=threshold=0.035:ratio=6:attack=15:release=300[mus]')
fl.append(''.join(f'[e{i}]' for i in range(len(ev)))+f'amix=inputs={len(ev)}:normalize=0[sfx]')
fl.append(f'[vo][mus][sfx]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},alimiter=limit=0.89:level=false[out]')
subprocess.run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','mix.wav'],check=True)
