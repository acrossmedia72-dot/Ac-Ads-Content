import subprocess,sys
D=0.3;DUR=37.5
segs=[(16.47,24.47,0.0),(0.47,8.97,8.0),(16.47,32.47,17.5),(32.47,36.47,33.5)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-1.0}:d=1.0[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',-0.15,.35),('pop',0.15,.35),('impact',0.95,.35),('pop',0.75,.35),('pop',2.95,.3),('pop',3.2,.28),('pop',3.7,.28),('pop',4.75,.28),('pop',5.75,.28),('cash',7.15,.6),('impact',7.15,.35),
 ('whoosh',7.4,.55),('ding',7.95,.25),('ding',8.15,.18),('ding',8.35,.18),('ding',8.55,.18),('ding',8.75,.18),('ding',8.95,.15),('ding',9.15,.15),('ding',9.35,.15),
 ('whoosh',10.6,.55),('pop',11.0,.25),('typing',11.5,.25),('whoosh',14.0,.45),('buzz',15.6,.5),('impact',15.6,.45),
 ('riser',16.2,.6),('impact',17.2,.85),('whoosh',17.25,.3),('pop',17.55,.35),('pop',18.35,.3),('pop',18.85,.3),('pop',19.55,.35),('pop',20.1,.3),('pop',20.35,.3),('pop',20.6,.35),('pop',21.3,.35),('ding',24.6,.45),('shimmer',25.45,.4),('pop',26.45,.35),('pop',27.3,.3),('pop',27.95,.35),('impact',28.85,.35),('cash',28.9,.3),
 ('whoosh',30.55,.55),('impact',30.9,.35),('pop',31.3,.3),('pop',31.9,.4),('impact',32.2,.35),('pop',32.6,.3),('typing',33.0,.35),('impact',33.15,.5),('pop',33.7,.35),('pop',34.8,.25)]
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
