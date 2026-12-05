import subprocess,sys
D=0.37;DUR=37.5
# different arrangement from reel 7: open on the gritty lead section
segs=[(24.0,32.0,0.0),(7.5,17.0,8.0),(16.0,24.0,17.5),(20.0,32.0,25.5)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-0.8}:d=0.8[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',0.0,.3),('impact',0.4,.3),('impact',1.1,.35),('impact',1.9,.3),('riser',3.6,.25),('impact',4.3,.35),('pop',3.2,.28),('pop',3.9,.28),('pop',6.2,.28),('cash',7.36,.6),('impact',7.36,.35),
 ('whoosh',7.65,.55),('whoosh',8.2,.3),('ding',8.7,.45),('pop',10.1,.25),('typing',9.0,.2),
 ('whoosh',11.05,.55),('impact',12.2,.4),('ding',12.9,.3),('ding',13.3,.25),('ding',13.7,.25),('pop',14.1,.3),('buzz',15.04,.55),('impact',15.04,.45),
 ('riser',16.13,.55),('impact',17.13,.85),('whoosh',17.15,.35),('pop',17.4,.35),('pop',18.6,.3),('pop',19.25,.3),('pop',19.7,.35),('pop',20.55,.3),('pop',21.0,.35),('pop',21.75,.35),('shimmer',23.45,.35),('cash',23.5,.3),('pop',24.85,.35),('pop',26.25,.3),('pop',27.4,.35),('ding',28.1,.45),('shimmer',28.15,.35),('cash',30.15,.4),('impact',30.15,.3),
 ('whoosh',31.4,.55),('impact',31.7,.4),('pop',32.35,.3),('pop',32.7,.4),('impact',33.2,.35),('pop',33.3,.3),('typing',34.0,.3),('impact',34.0,.55),('shimmer',34.05,.35),('pop',34.5,.35),('pop',35.1,.25)]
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
