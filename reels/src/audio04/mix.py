import subprocess,sys
D=0.18;DUR=35.5
segs=[(22.0,30.0,0.0),(4.0,10.5,8.0),(19.0,20.0,14.5),(0.0,12.0,15.5),(22.0,30.5,27.5)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-1.2}:d=1.2[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',-0.15,.45),('shimmer',0.3,.4),('pop',0.6,.4),('whoosh',2.4,.3),('pop',2.6,.35),('pop',3.0,.3),('pop',3.5,.3),('pop',4.4,.3),('pop',5.4,.3),('cash',6.75,.6),('impact',6.75,.35),
 ('whoosh',7.2,.5),('pop',7.35,.3),('ding',8.35,.4),('ding',8.75,.3),('ding',9.15,.3),('ding',9.55,.3),('shimmer',10.16,.3),
 ('whoosh',11.65,.5),('whoosh',11.9,.3),('pop',12.75,.3),('whoosh',13.6,.3),('buzz',13.84,.6),('impact',13.84,.35),('pop',14.2,.3),
 ('riser',14.32,.55),('impact',15.32,.85),('pop',15.55,.35),('pop',16.45,.35),('shimmer',17.2,.3),('pop',18.56,.3),('pop',18.8,.3),('pop',19.5,.35),('pop',19.92,.35),('ding',19.95,.4),('pop',21.5,.3),('pop',21.85,.35),('cash',21.9,.4),('shimmer',22.2,.4),
 ('whoosh',23.96,.5),('shimmer',24.3,.4),('pop',24.4,.35),('pop',25.75,.35),('shimmer',27.8,.45),('ding',27.85,.45),
 ('whoosh',28.85,.55),('impact',29.05,.45),('shimmer',29.15,.4),('pop',29.55,.35),('pop',29.95,.4),('whoosh',30.3,.2),('typing',30.9,.45),('pop',31.2,.4),('shimmer',31.3,.35),('pop',31.6,.35),('shimmer',32.2,.3)]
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
