import subprocess,re,sys
f,d=sys.argv[1:]
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-38dB:d=1.4','-f','null','-'],capture_output=True,text=True).stderr
s=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; e=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
print(len(s),'gaps',[round(b-a,2) for a,b in zip(s,e)])
seg=[(a,b) for a,b in zip([0]+e,s+[D]) if b-a>.15]; print(len(seg),'lines',[round(b-a,2) for a,b in seg])
for i,(a,b) in enumerate(seg): subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,a-.08)),'-to',str(b+.15),'-i',f,'-q:a','1',f'{d}/{i+1:02d}.mp3'],check=True)
