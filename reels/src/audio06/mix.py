import subprocess,sys
D=0.5;DUR=36.5
segs=[(16.0,24.5,0.0),(0.0,7.0,8.5),(16.0,30.0,16.5),(28.0,34.0,30.5)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-1.0}:d=1.0[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',-0.3,.35),('whoosh',0.15,.3),('impact',1.0,.35),('pop',0.8,.35),('pop',3.0,.3),('pop',3.2,.28),('pop',3.9,.28),('pop',5.2,.28),('pop',6.0,.28),('cash',7.52,.6),('impact',7.52,.35),
 ('whoosh',7.75,.55),('pop',8.3,.25),('pop',8.75,.25),('pop',9.2,.25),('pop',9.65,.25),('pop',10.1,.25),('pop',10.55,.25),('typing',8.5,.2),
 ('whoosh',11.35,.55),('whoosh',12.1,.35),('whoosh',14.5,.3),('buzz',15.0,.55),('impact',15.0,.45),('pop',15.35,.3),
 ('riser',15.05,.6),('impact',16.0,.85),('whoosh',16.05,.3),('pop',16.3,.35),('pop',17.05,.3),('pop',17.65,.35),('pop',17.95,.3),('pop',19.05,.35),('pop',19.6,.3),('pop',20.75,.35),('pop',21.9,.35),('shimmer',22.0,.3),('ding',25.5,.45),('shimmer',25.55,.4),('impact',26.8,.35),('cash',26.85,.3),
 ('whoosh',29.9,.55),('impact',30.25,.35),('pop',30.6,.3),('pop',31.2,.4),('impact',31.5,.35),('pop',31.85,.3),('typing',32.25,.35),('impact',32.4,.5),('pop',32.95,.35),('pop',34.1,.25)]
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
