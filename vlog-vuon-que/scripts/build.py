#!/usr/bin/env python3
"""Build the vlog from plan.json (fields: references/plan.md)."""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
FPS, X = 30, 10   # X = transition length in frames
TR = {'fade','smoothleft','smoothright','smoothup','smoothdown','zoomin'}
def ff(c): subprocess.run(['ffmpeg','-v','error','-y']+c, check=True)
def probe(f):
    j = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,color_transfer:format=duration','-of','json',f]))
    v = next(s for s in j['streams'] if s['codec_type']=='video')
    return float(j['format']['duration']), v.get('color_transfer') in ('arib-std-b67','smpte2084'), any(s['codec_type']=='audio' for s in j['streams'])

ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('out'); ap.add_argument('--work', required=True); a = ap.parse_args()
P = json.load(open(a.plan, encoding='utf-8')); W = os.path.abspath(a.work); os.makedirs(W, exist_ok=True); S = P['shots']
THEME = f'{A}/nhac_chu_de_kenh.mp3'
if P.get('music','theme') == 'theme' and not os.path.isfile(THEME):   # the theme is private, so a fresh clone has no copy
    u = glob.glob(os.path.expanduser('~/.claude/uploads/**/*nhac_chu_de_kenh*.mp3'), recursive=True)
    if not u: sys.exit('Missing assets/nhac_chu_de_kenh.mp3: ask the user to upload the channel theme, or set "music": null')
    shutil.copy(max(u, key=os.path.getmtime), THEME)
def find(c):
    if os.path.isfile(c): return os.path.abspath(c)
    m = sorted(f for f in glob.glob(os.path.join(P.get('clips_dir','.'),'*')) if c in os.path.basename(f))
    if not m: sys.exit(f'No clip matches "{c}"')
    if len(m) > 1: print(f'note: "{c}" matches {len(m)} files, using {os.path.basename(m[0])}; give the full path to choose another')
    return os.path.abspath(m[0])

for i, s in enumerate(S):
    s['f'] = find(s['clip']); s['img'] = s['f'].lower().endswith(('.jpg','.jpeg','.png','.webp'))
    if s['img']: s['in'] = 0; s['len'] = s.get('out') or s['len']; s['d'], s['hdr'], s['aud'] = 1e9, False, False
    else: s['d'], s['hdr'], s['aud'] = probe(s['f'])
    s.setdefault('out', s['len']); s.setdefault('trans','fade')
    if s['in'] < 0 or s['in']+s['len'] > s['d']+.02: sys.exit(f"shot {i+1} {s['clip']}: {s['in']}+{s['len']}s runs past the clip ({s['d']:.2f}s)")
    if s['trans'] not in TR: sys.exit(f"shot {i+1}: unknown trans {s['trans']}")
    if s['out'] < s['len']-.01 or s.get('real',0) > s['len']: sys.exit(f"shot {i+1}: out must be >= len, and real <= len")
    if not 1.9 <= s['out'] <= 3.1: print(f"note: shot {i+1} {s['clip']} lasts {s['out']}s (target 2-3s)")
    for l in re.sub('[{}]','',s.get('text') or '').split('|'):
        if len(l) > 26: print(f'note: long caption line ({len(l)} chars): {l}')

def photo(s):
    """Camera move over a still: move = [[x, y, zoom], [x, y, zoom]], centre as 0-1 of the photo, zoom >= 1."""
    m = s.get('move') or [[.5,.5,1],[.5,.5,1.12]]; n = round(s['out']*FPS)
    key = hashlib.md5(json.dumps([s['f'],os.path.getsize(s['f']),m,n,1]).encode()).hexdigest()[:12]
    s['seg'], s['n'] = f'{W}/{key}.mkv', n
    if os.path.exists(s['seg']): return
    ff(['-i',s['f'],'-vf','scale=-2:2880:flags=lanczos,format=yuv444p','-frames:v','1','-update','1',f'{W}/{key}.png'])
    w, h = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f'{W}/{key}.png']).decode().strip().split(',')[:2])
    H = min(h, w*16/9); e = []
    for x, y, z in m:                    # corners of the 9:16 window, kept inside the photo
        a, b = H*9/16/max(z,1)/2, H/max(z,1)/2; x, y = min(max(x*w,a),w-a), min(max(y*h,b),h-b); e.append((x-a, y-b, x+a, y+b))
    p = f'min(on/{max(n-1,1)}\\,1)'; p = f'({p}*{p}*(3-2*{p}))'
    L, T, R, B = (f'({u:.2f}+({v-u:.2f})*{p})' for u, v in zip(*e))
    tmp = s['seg']+'.part.mkv'
    ff(['-loop','1','-framerate',str(FPS),'-t',str(n/FPS+.1),'-i',f'{W}/{key}.png','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',
        f"[0:v]perspective=x0='{L}':y0='{T}':x1='{R}':y1='{T}':x2='{L}':y2='{B}':x3='{R}':y3='{B}':interpolation=cubic:eval=frame,scale=1080:1920:flags=area,setsar=1,format=yuv420p[v]",
        '-map','[v]','-map','1:a','-frames:v',str(n),'-t',str(n/FPS),'-c:v','libx264','-preset','veryfast','-crf','12','-c:a','pcm_s16le',tmp]); os.replace(tmp, s['seg']); os.remove(f'{W}/{key}.png')

def seg(s):
    if s['img']: return photo(s)
    slow = s['out'] > s['len']+.01; r = (s.get('real',0) if slow else s['len']); n = round(s['out']*FPS); g = s.get('gain',0)
    key = hashlib.md5(json.dumps([s['f'],os.path.getsize(s['f']),s['in'],s['len'],s['out'],r,g,2]).encode()).hexdigest()[:12]
    s['seg'], s['n'] = f'{W}/{key}.mkv', n
    if os.path.exists(s['seg']): return
    nr = round(r*FPS) if slow else n; nt = n-nr
    b = ('zscale=t=linear:npl=203,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,' if s['hdr'] else '')
    b += 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=yuv420p'
    p, l = ['[0:v]setpts=PTS-STARTPTS'+(',split[p][q]' if nr and nt else '[p]' if nr else '[q]')], ''
    if nr: p.append(f"[p]trim=0:{r+(.1 if not slow else 0)},fps={FPS},{b},tpad=stop=9:stop_mode=clone,trim=end_frame={nr},setpts=PTS-STARTPTS[r]"); l += '[r]'
    if nt:
        k = (nt/FPS)/(s['len']-r)   # a little extra source keeps the interpolated tail from freezing
        p.append(f"[q]trim={r}:{s['len']+.1},setpts=(PTS-STARTPTS)*{k},{b},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,setpts=PTS-STARTPTS,tpad=stop=30:stop_mode=clone,trim=end_frame={nt},setpts=PTS-STARTPTS[t]"); l += '[t]'
    p.append(f"{l}concat=n={len(l)//3}:v=1,fps={FPS}[v]"); D = n/FPS
    if g is None or not s['aud'] or r < .15: p.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{D}[a]')
    else:
        e = min(r, D); p.append(f"[0:a]asetpts=PTS-STARTPTS,atrim=0:{e},aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,afade=t=in:d=0.04,afade=t=out:st={e-.12}:d=0.12,apad,atrim=0:{D}[a]")
    tmp = s['seg']+'.part.mkv'
    ff(['-ss',str(s['in']),'-t',str(s['len']+.12),'-i',s['f'],'-filter_complex',';'.join(p),'-map','[v]','-map','[a]','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','12','-c:a','pcm_s16le',tmp]); os.replace(tmp, s['seg'])
with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as x: list(x.map(seg, S))

I, F, au, whoosh, t, prev = [], [], [], [], 0, ''
for i, s in enumerate(S):
    h = bool(s.get('hold')) and i > 0; k = s['n']+(X if h else 0); st = t-X if i else 0; t = st+k; s['st'], s['k'], s['h'] = st, k, h
    I += ['-i', s['seg']]; v = f'[{i}:v]'+(f'tpad=start={X}:start_mode=clone,' if h else '')
    if s.get('push'):
        q = f"{s['push']}*min(on/{k}\\,1)/2"
        v += f"perspective=x0='W*{q}':y0='H*{q}':x1='W*(1-{q})':y1='H*{q}':x2='W*{q}':y2='H*(1-{q})':x3='W*(1-{q})':y3='H*(1-{q})':interpolation=cubic:eval=frame,"
    F.append(v+f'setpts=PTS-STARTPTS,fps={FPS},settb=1/{FPS},format=yuv420p[s{i}]')
    if i: F.append(f"[{prev}][s{i}]xfade=transition={s['trans']}:duration={X/FPS}:offset={st/FPS}[x{i}]"); prev = f'x{i}'
    else: prev = 's0'
    if i and s['trans'] != 'fade': whoosh.append(max(0, st/FPS-.08))
    au.append(f"[{i}:a]afade=t=in:d=0.08,adelay={round((st+(X if h else 0))/FPS*1000)}:all=1[a{i}]")
D = t/FPS

def ts(x): return f'{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}'
ev = []
def cap(b, e, x, top=False):
    x = x.replace('{','\x01').replace('}','\x02').replace('|','\\N').replace('\x01','{\\c&H3CD8FF&}').replace('\x02','{\\c&HFFFFFF&}')
    t = f'\\an8\\pos(540,{300 if top is True else top})' if top else ''
    ev.append(f'Dialogue: 0,{ts(b)},{ts(e)},C,,0,0,0,,{{{t}\\fad(140,120)\\fscx86\\fscy86\\t(0,170,\\fscx100\\fscy100)}}{x}')
if P.get('title'):                       # name of the video, on screen from the first frame
    q = P['title']; x = q['text'].replace('|','\\N')
    ev.append(f"Dialogue: 1,{ts(0)},{ts(q.get('out',3))},C,,0,0,0,,{{\\an8\\pos(540,{q.get('y',150)})\\fs{q.get('size',96)}\\c&H3CD8FF&\\fad(0,250)}}{x}")
for i, s in enumerate(S):
    b = (s['st']+(X*.7 if i else 2))/FPS; e = (s['st']+s['k']-X*.6)/FPS if i < len(S)-1 else D-.25
    if s.get('texts'):
        for q in s['texts']: cap(max(b, s['st']/FPS+q[0]), min(e+.15, s['st']/FPS+q[1]), q[2], s.get('top'))
    elif s.get('text'): cap(b+s.get('text_delay',0), e, s['text'], s.get('top'))
open(f'{W}/c.ass','w',encoding='utf-8').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Be Vietnam Pro ExtraBold,112,&H00FFFFFF,&H00FFFFFF,&H00203018,&H80000000,0,0,0,0,100,100,0,0,1,6,3,2,90,90,470,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''+'\n'.join(ev)+'\n')
os.makedirs(f'{W}/fonts', exist_ok=True); shutil.copy(f'{A}/BeVietnamPro-ExtraBold.ttf', f'{W}/fonts/')

m = len(S); amb = [f'[a{i}]' for i in range(m)]; mix = ['[amb]']; F += au
if P.get('bed'):
    B = P['bed']; L = B['len']; I += ['-ss',str(B['in']),'-t',str(L),'-i',find(B['clip'])]
    F.append(f"[{m}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,asplit[bx][by];[by]areverse[bz];[bx][bz]concat=v=0:a=1,aloop={int(D/(2*L))+1}:size={int(2*L*48000)},atrim=0:{D}[bed]"); amb.insert(0,'[bed]'); m += 1
mus = P.get('music','theme')
F.append(f"{''.join(amb)}amix={len(amb)}:normalize=0:duration=longest,apad=whole_dur={D},atrim=0:{D},highpass=f=120:p=2,highpass=f=120,loudnorm=I={-24 if mus else -18}:TP={-6 if mus else -2}:LRA=11,aresample=48000[amb]")
if mus:
    mf = THEME if mus == 'theme' else os.path.abspath(mus)
    ml = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mf]))
    I += ['-stream_loop',str(int(D//ml)),'-t',str(D+1),'-i',mf]   # finite on purpose: an endless input never lets ffmpeg exit
    F.append(f'[{m}:a]atrim=0:{D},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,afade=t=out:st={D-2}:d=2,loudnorm=I=-17:TP=-3:LRA=9,aresample=48000[mu]'); mix.append('[mu]')
if whoosh:
    w = f'{W}/whoosh.wav'; ff(['-f','lavfi','-i','anoisesrc=d=0.5:r=48000:a=0.35:seed=3','-af','highpass=f=350,lowpass=f=2600,afade=t=in:d=0.25:curve=qsin,afade=t=out:st=0.25:d=0.25:curve=qsin,volume=-14dB,aformat=channel_layouts=stereo',w])
    n = len(whoosh); F.append(f"amovie='{w}',asplit={n}"+''.join(f'[w{i}]' for i in range(n)))
    for i, x in enumerate(whoosh): F.append(f'[w{i}]adelay={round(x*1000)}:all=1[y{i}]')
    F.append(''.join(f'[y{i}]' for i in range(n))+f'amix={n}:normalize=0:duration=longest,apad=whole_dur={D},atrim=0:{D}[wh]'); mix.append('[wh]')
F.append(f"{''.join(mix)}amix={len(mix)}:normalize=0:duration=first,alimiter=limit=0.8:level=0,volume=0.3dB,afade=t=out:st={D-.5}:d=0.5[a]")
F.append(f'[{prev}]'+(P['look']+',' if P.get('look') else '')+f'ass=c.ass:fontsdir=fonts,fade=t=out:st={D-.35}:d=0.35[v]')
out = os.path.abspath(a.out); os.chdir(W)
ff(I+['-filter_complex',';'.join(F),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','16M','-bufsize','24M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',out])

for s in S: print(f"{s['st']/FPS:6.2f}s  {s['clip']:<14} {re.sub('[{}]','',(s.get('text') or '')).replace('|',' ')}")
print(f'{out}: {D:.2f}s, {os.path.getsize(out)/1e6:.0f} MB')
q = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-filter_complex',f"[0:v]split[u][z];[u]scale=270:-2,freezedetect=n=0.0005:d=0.12[u1];[z]fps=1,scale=-2:420,tile=10x{int(D)//10+1}[z1];[0:a]ebur128=peak=true:framelog=quiet[a]",'-map','[u1]','-f','null','-','-map','[a]','-f','null','-','-map','[z1]','-frames:v','1','-update','1',f'{W}/check.jpg','-y'], capture_output=True, text=True).stderr
for l in q.splitlines():
    if re.search(r'freeze_(start|duration)| I: |Peak:', l): print(l.split('] ')[-1].strip())
print(f'{W}/check.jpg')
