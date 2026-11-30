import subprocess
D=0.25
ev=[('whoosh',-0.2,.45),('shimmer',0.45,.4),('pop',0.5,.4),('whoosh',2.5,.3),('pop',2.7,.35),('pop',3.1,.3),('pop',3.55,.3),('pop',4.25,.3),('pop',5.2,.3),('cash',5.9,.6),('impact',5.9,.35),
 ('whoosh',6.95,.5),('pop',7.2,.35),('pop',7.5,.2),('pop',7.62,.2),('pop',7.74,.2),('pop',7.86,.2),('ding',8.4,.35),('buzz',9.84,.6),('impact',9.86,.35),('pop',10.0,.3),('pop',10.16,.3),
 ('whoosh',10.35,.5),('pop',10.5,.35),('whoosh',12.7,.35),('pop',13.45,.3),('pop',13.85,.3),('pop',14.25,.3),
 ('riser',14.22,.6),('impact',15.22,.85),('pop',15.5,.35),('shimmer',16.84,.3),('ding',17.95,.45),('shimmer',18.1,.35),('ding',19.25,.45),('pop',21.3,.3),('pop',21.85,.35),('pop',22.5,.35),('pop',23.95,.3),('pop',24.7,.3),('pop',25.25,.3),('pop',25.6,.35),('shimmer',25.9,.5),('cash',25.95,.35),
 ('whoosh',26.45,.5),('shimmer',26.6,.4),('pop',27.75,.35),('shimmer',28.85,.45),('ding',28.9,.45),
 ('whoosh',29.5,.55),('impact',29.7,.45),('shimmer',29.8,.4),('pop',30.25,.35),('pop',30.62,.4),('whoosh',30.95,.2),('typing',31.55,.45),('pop',31.8,.4),('shimmer',31.9,.35),('pop',32.25,.35),('shimmer',32.8,.3)]
inp=['-i','vo.mp3','-i','music_arr.wav'];fl=[]
for i,(n,t,v) in enumerate(ev):
    inp+=['-i',n+'.mp3'];ms=max(0,int((t+D)*1000))
    fl.append(f'[{i+2}:a]aresample=44100,volume={v},adelay={ms}|{ms}[e{i}]')
fl.append(f'[0:a]aresample=44100,adelay={int(D*1000)}|{int(D*1000)},highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=6,apad=whole_dur=36,asplit=2[vo][sc]')
fl.append('[1:a]volume=0.41[m0]')
fl.append('[m0][sc]sidechaincompress=threshold=0.035:ratio=6:attack=15:release=300[mus]')
fl.append(''.join(f'[e{i}]' for i in range(len(ev)))+f'amix=inputs={len(ev)}:normalize=0[sfx]')
fl.append('[vo][mus][sfx]amix=inputs=3:normalize=0:duration=longest,atrim=0:36,alimiter=limit=0.89:level=false[out]')
subprocess.run(['ffmpeg','-y','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','mix.wav'],check=True)
