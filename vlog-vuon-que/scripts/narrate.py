#!/usr/bin/env python3
"""Storytelling voice-over version (fields: references/giong-ke.md).

  narrate.py script plan.json                          text to paste into the voice tool
  narrate.py split rec.mp3 voice_dir --count N         one recording -> 01.mp3, 02.mp3 ...
  narrate.py split fix.mp3 voice_dir --lines 2,5       re-recorded lines replace those numbers
  narrate.py build plan.json out.mp4 --voice voice_dir --work dir [--dry]
"""
import argparse, array, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); F, X, SR = 30, 10, 16000   # fps and transition frames match build.py
def ff(c): subprocess.run(['ffmpeg','-v','error','-y']+c, check=True)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
def plain(x): return re.sub('[{}~]','',x).replace('|',' ')
def caps(l): return [x for s in l.get('shots',[]) for x in s.get('captions',[])] or [l['caption']]
def load(p): return json.load(open(p, encoding='utf-8'))

def script(a):
    t = '<#2#>'.join(l.get('say') or ' '.join(map(plain, caps(l))) for l in load(a.plan)['lines'])
    print(t); print(f"\n{len(load(a.plan)['lines'])} lines, {len(t)} characters", file=sys.stderr)

def split(a):
    o = subprocess.run(['ffmpeg','-hide_banner','-i',a.rec,'-af',f'silencedetect=n={a.db}dB:d={a.gap}','-f','null','-'], capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', o)]; e = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', o)]
    seg = [(x, y) for x, y in zip([0]+e, s+[dur(a.rec)]) if y-x > .15]
    names = [int(x) for x in a.lines.split(',')] if a.lines else list(range(1, len(seg)+1)); want = len(names) if a.lines else a.count
    print(len(seg), 'lines:', [round(y-x,2) for x, y in seg])
    if want and len(seg) != want: sys.exit(f'expected {want} lines, found {len(seg)}; nothing written. Try --gap or --db, or record again with clearer pauses')
    os.makedirs(a.dir, exist_ok=True)
    for n, (x, y) in zip(names, seg): ff(['-ss',str(max(0,x-.08)),'-to',str(y+.15),'-i',a.rec,'-q:a','1',f'{a.dir}/{n:02d}.mp3'])

def voice(a, n):
    r, f, cut = f'{a.voice}/{n:02d}.mp3', f'{a.work}/v{n:02d}.wav', 'silenceremove=start_periods=1:start_threshold=-45dB'
    if not os.path.exists(r): sys.exit(f'missing voice line {r}')
    ff(['-i',r,'-af',f'{cut},areverse,{cut},areverse,aresample=48000',f])
    p = array.array('h', subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','s16le','-'])); h = SR//100
    return f, len(p)/SR, [20*math.log10(1+math.sqrt(sum(x*x for x in p[i:i+h])/h)) for i in range(0, len(p)-h, h)]

def pauses(n, e, d, ph):
    """Where the voice really pauses between captions: quietest 0.1 s near the syllable-count estimate."""
    w = [len(plain(x).split())+.7 for x in ph]; out, acc = [], 0
    for i, q in enumerate(w[:-1]):
        acc += q; c = acc/sum(w)*d; lo = max(8, int((c-.6)*100), int(out[-1]*100)+30 if out else 0); hi = min(len(e)-8, int((c+.6)*100))
        z, b = min(((sum(e[k-5:k+5])/10+14*abs(k/100-c), k/100) for k in range(lo, hi)), default=(0, c))
        k = int(b*100); lv = sum(e[max(0,k-5):k+5])/10
        if lv > 58: print(f'note: line {n}: no clear pause after "{plain(ph[i])}"; the cut there may feel off')
        out.append(b)
    return out

def build(a):
    P = load(a.plan); a.work = os.path.abspath(a.work); os.makedirs(a.work, exist_ok=True)
    t, vo, shots, cuts, cap, tock = 0, [], [], [], [], []
    for n, l in enumerate(P['lines'], 1):
        f, d, e = voice(a, n); sh = l.get('shots'); ph = caps(l)
        if not sh:                       # same shot as the line before, spoken at a moment inside it
            s = max(t+.3, cuts[-1]+X/2/F+l.get('at',0)); cap.append((len(shots)-1, s, s+d, ph[0]))
        else:
            if l.get('breath'): cuts.append(t+.02); shots.append(l['breath'])      # wordless shot
            if 'land' in l and shots: c = max(t+.25, cuts[-1]+1.35); s = c+X/2/F+l['land']
            else: s = t+l.get('gap', 1.55 if l.get('breath') else .38 if shots else .25); c = s-(.3 if sh[0].get('hold') else .14)
            b, j = [0]+pauses(n, e, d, ph)+[d], 0
            for m, q in enumerate(sh):
                cuts.append((c if m == 0 else s+b[j]-(.22 if q.get('hold') else .04)) if shots else 0); shots.append(q)
                for x in q.get('captions',[]): cap.append((len(shots)-1, s+b[j], s+b[j+1], x)); j += 1
        if l.get('count'): tock.append((s, l['count']))
        vo.append((f, s)); t = s+d
    end = t+.85; st = [0]+[round(c*F)-X//2 for c in cuts[1:]]+[round(end*F)-X]
    B = {k: v for k, v in P.items() if k != 'lines'}; B['shots'] = []
    for i, q in enumerate(shots):
        q = {k: v for k, v in q.items() if k != 'captions'}; m = q.pop('max', 999); o = (st[i+1]+X-st[i]-(X if q.get('hold') and i else 0))/F
        q['out'] = o; q['len'] = min(m, o)
        if o <= m+.01: q.pop('real', None); q['len'] = o
        q['texts'] = [[x-st[i]/F-.04, min(y+.12, (st[i+1]+X)/F)-st[i]/F, z] for k, x, y, z in cap if k == i and z[0] != '~']   # '~': spoken, not shown
        for u, w in zip(q['texts'], q['texts'][1:]): u[1] = min(u[1], w[0])     # captions never overlap
        B['shots'].append(q)
        print(f"{cuts[i]:6.2f}s {q['clip']:<14}{o:5.2f}s {'slow x%.1f' % (o/m) if o > m+.01 else '':9} {' / '.join(('(ẩn) ' if z[0] == '~' else '')+plain(z) for k, *_, z in cap if k == i)}")
        if o < .9: print(f'  note: only {o:.2f}s on screen; merge this shot with a neighbour')
        if o > m*3: print('  note: slowed more than 3x; use a longer clip or shorter line')
    print(f'total {end:.2f}s')
    if a.dry: return
    bp, base, out = f'{a.work}/build_plan.json', f'{a.work}/base.mp4', os.path.abspath(a.out); json.dump(B, open(bp,'w',encoding='utf-8'), ensure_ascii=False)
    subprocess.run([sys.executable, f'{HERE}/build.py', bp, base, '--work', a.work], check=True, stdout=open(f'{a.work}/build.log','w'))
    D = dur(base); I = ['-i',base]; G, L = [], ''
    for i, (f, s) in enumerate(vo): I += ['-i',f]; G.append(f"[{i+1}:a]afade=t=in:d=0.01,aformat=channel_layouts=stereo,adelay={round(s*1000)}:all=1[n{i}]"); L += f'[n{i}]'
    fit = f'normalize=0:duration=longest,apad=whole_dur={D},atrim=0:{D}'
    G.append(f"{L}amix={len(vo)}:{fit},highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14.5:TP=-2:LRA=8,aresample=48000,asplit[vo][sc]")
    G.append('[0:a]volume=-3dB[bg];[bg][sc]sidechaincompress=threshold=0.025:ratio=5:attack=60:release=600[dk]'); mix = '[dk][vo]'
    if tock:                             # soft wooden tock, rising with the count
        for i, (s, k) in enumerate(tock):
            h = 523.25*2**([0,2,4,7,9,12][min(k,6)-1]/12)
            G.append(f"aevalsrc='0.22*exp(-14*t)*(sin(2*PI*{h}*t)+0.35*sin(2*PI*{h*3}*t)*exp(-30*t))':d=0.6:s=48000,aformat=channel_layouts=stereo,adelay={round(max(0,s-.12)*1000)}:all=1[p{i}]")
        G.append(''.join(f'[p{i}]' for i in range(len(tock)))+f'amix={len(tock)}:{fit}[pp]'); mix += '[pp]'
    G.append(f"{mix}amix={mix.count('[')}:normalize=0:duration=first,volume=1.5dB,alimiter=limit=0.8:level=0,afade=t=out:st={D-.6}:d=0.6[a]")
    ff(I+['-filter_complex',';'.join(G),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',out])
    q = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-vn','-af','ebur128=peak=true:framelog=quiet','-f','null','-'], capture_output=True, text=True).stderr
    print(f'{out}: {D:.2f}s, {os.path.getsize(out)/1e6:.0f} MB', *[x.strip() for x in q.splitlines() if re.search(r' I: |Peak:', x)])
    print(f'{a.work}/check.jpg'); print(*[x for x in open(f'{a.work}/build.log') if 'freeze' in x], sep='')

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('script'); p.add_argument('plan')
p = sp.add_parser('split'); p.add_argument('rec'); p.add_argument('dir'); g = p.add_mutually_exclusive_group(required=True); g.add_argument('--count', type=int); g.add_argument('--lines'); p.add_argument('--gap', type=float, default=1.4); p.add_argument('--db', type=float, default=-38)
p = sp.add_parser('build'); p.add_argument('plan'); p.add_argument('out'); p.add_argument('--voice', required=True); p.add_argument('--work', required=True); p.add_argument('--dry', action='store_true')
a = ap.parse_args(); globals()[a.cmd](a)
