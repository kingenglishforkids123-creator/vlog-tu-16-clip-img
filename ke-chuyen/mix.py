import json,sys,subprocess
v,out=sys.argv[1:]; M=json.load(open(f'w{v}/mix.json')); b=f'base_{v}.mp4'
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',b]))
I=['-i',b]; F=[]; L=''
for i,(f,a) in enumerate(M['vo']): I+=['-i',f]; F.append(f"[{i+1}:a]afade=t=in:d=0.01,aformat=channel_layouts=stereo,adelay={round(a*1000)}:all=1[n{i}]"); L+=f'[n{i}]'
F.append(f"{L}amix={len(M['vo'])}:normalize=0:duration=longest,apad=whole_dur={D},atrim=0:{D},highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14.5:TP=-2:LRA=8,aresample=48000,asplit[vo][sc]")
# soft wooden tock, rising with the count
P=''
for a,k in M['pops']:
    h=[523.25,587.33,659.25,783.99][k]; F.append(f"aevalsrc='0.22*exp(-14*t)*(sin(2*PI*{h}*t)+0.35*sin(2*PI*{h*3}*t)*exp(-30*t))':d=0.6:s=48000,aformat=channel_layouts=stereo,adelay={round(max(0,a-.12)*1000)}:all=1[p{k}]"); P+=f'[p{k}]'
F.append(f"{P}amix={len(M['pops'])}:normalize=0:duration=longest,apad=whole_dur={D},atrim=0:{D}[pp]")
F.append(f"[0:a]volume=-3dB[bg];[bg][sc]sidechaincompress=threshold=0.025:ratio=5:attack=60:release=600[dk];[dk][vo][pp]amix=3:normalize=0:duration=first,volume=1.5dB,alimiter=limit=0.8:level=0,afade=t=out:st={D-.6}:d=0.6[a]")
subprocess.run(['ffmpeg','-v','error','-y']+I+['-filter_complex',';'.join(F),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',out],check=True)
