import subprocess,sys
D=0.12;DUR=39.0
segs=[(16.0,23.5,0.0),(6.0,16.0,7.5),(16.0,26.0,17.5),(20.0,32.5,27.5)]
fl=[]
for i,(a,b,o) in enumerate(segs):
    fl.append(f'[0:a]atrim={a}:{b+0.02},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.005}:d=0.02,adelay={int(o*1000)}|{int(o*1000)}[m{i}]')
fl.append(''.join(f'[m{i}]' for i in range(len(segs)))+f'amix=inputs={len(segs)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR},afade=t=out:st={DUR-0.8}:d=0.8[mus]')
subprocess.run(['ffmpeg','-y','-v','error','-i','beat.mp3','-filter_complex',';'.join(fl),'-map','[mus]','-ar','44100','music_arr.wav'],check=True)
ev=[('whoosh',0.0,.3),('impact',1.05,.4),('shimmer',1.2,.3),('impact',4.3,.35),('pop',3.2,.28),('pop',3.8,.28),('pop',5.6,.28),('cash',6.8,.6),('impact',6.8,.35),
 ('whoosh',7.2,.55),('whoosh',8.8,.25),('whoosh',8.92,.2),('whoosh',9.04,.2),('whoosh',9.16,.2),('whoosh',9.28,.2),('whoosh',9.4,.2),('pop',10.4,.25),('pop',10.52,.2),('pop',10.64,.2),('pop',10.76,.2),('pop',10.88,.2),('pop',11.0,.2),('buzz',11.4,.3),('impact',11.5,.35),
 ('whoosh',12.5,.55),('pop',13.3,.25),('pop',13.48,.25),('pop',13.66,.25),('pop',13.84,.25),('pop',14.02,.25),('pop',14.2,.25),('impact',14.6,.35),('buzz',16.15,.5),('impact',16.2,.45),
 ('riser',16.38,.55),('impact',17.38,.85),('whoosh',17.4,.35),('pop',17.7,.35),('pop',18.6,.3),('pop',18.95,.3),('pop',19.6,.35),('pop',20.0,.3),('pop',20.4,.3),('pop',20.7,.3),('pop',22.0,.35),('shimmer',24.5,.45),('cash',24.55,.35),('pop',28.5,.3),('ding',30.05,.45),('shimmer',30.1,.35),('pop',31.5,.35),
 ('whoosh',32.95,.55),('impact',33.2,.4),('pop',33.9,.3),('pop',34.25,.4),('impact',34.8,.35),('pop',34.9,.3),('typing',35.4,.35),('impact',35.4,.55),('shimmer',35.45,.35),('pop',35.95,.35),('pop',36.5,.25)]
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
