#!/usr/bin/env python3
"""Contact sheets, sound pictures, lengths and duplicate check for a set of clips."""
import argparse, hashlib, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

def run(c): return subprocess.run(c, check=True, capture_output=True, text=True).stdout
def probe(f):
    j = json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,color_transfer:stream_side_data=rotation:format=duration','-of','json',f]))
    v = next(s for s in j['streams'] if s['codec_type']=='video')
    return float(j['format']['duration']), v, any(s['codec_type']=='audio' for s in j['streams'])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('clips', nargs='+'); ap.add_argument('--out', required=True); ap.add_argument('--cols', type=int, default=9)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); C = a.cols
    def one(it):
        i, f = it; d, v, aud = probe(f); n = os.path.splitext(os.path.basename(f))[0].split('-')[-1][-12:].replace(':','').replace("'",'')
        s = f'{a.out}/row{i:03d}.png'
        subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-i',f,'-vf',f"fps={C/d*1.02},scale=226:400:force_original_aspect_ratio=decrease,pad=226:400:(ow-iw)/2:(oh-ih)/2,setsar=1,drawtext=text='{n} %{{pts\\:flt}}':fontcolor=yellow:fontsize=17:box=1:boxcolor=black,tile={C}x1",'-frames:v','1','-update','1',s], check=True)
        p = f'{a.out}/snd{i:03d}.png'
        src = '[0:a]volume=20dB,' if aud else 'anullsrc=d=1,'
        subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-filter_complex',f"{src}showspectrumpic=s=500x220:stop=6000:legend=0,drawtext=text='{n}  {d:.1f}s':fontcolor=white:fontsize=24[v]",'-map','[v]','-frames:v','1','-update','1',p], check=True)
        # identical picture = same small raw frames
        raw = subprocess.run(['ffmpeg','-v','error','-threads','1','-t','3','-i',f,'-an','-vf','fps=4,scale=32:32,format=gray','-f','rawvideo','-'], check=True, capture_output=True).stdout
        return f, d, v, aud, s, p, hashlib.md5(raw).hexdigest()
    with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as x: R = list(x.map(one, enumerate(a.clips)))
    seen = {}
    for f, d, v, aud, _, _, h in R:
        note = [] if aud else ['no sound']
        if v.get('color_transfer') in ('arib-std-b67','smpte2084'): note.append('HDR')
        key = (h, round(d, 1))
        if key in seen: note.append('DUPLICATE of '+os.path.basename(seen[key]))
        seen.setdefault(key, f); print(f'{d:7.2f}s  {os.path.basename(f)}  {" ".join(note)}')
    for g in range(0, len(R), 4):
        rows = [r[4] for r in R[g:g+4]]; o = f'{a.out}/sheet_{g//4+1:02d}.jpg'
        fc = f'vstack={len(rows)}' if len(rows) > 1 else 'null'
        subprocess.run(['ffmpeg','-v','error','-y']+[y for r in rows for y in ('-i', r)]+['-filter_complex',fc,'-frames:v','1','-update','1',o], check=True); print(o)
    n = len(R); subprocess.run(['ffmpeg','-v','error','-y','-start_number','0','-i',f'{a.out}/snd%03d.png','-vf',f'tile=3x{(n+2)//3}','-frames:v','1','-update','1',f'{a.out}/sound.jpg'], check=True)
    print(f'{a.out}/sound.jpg')
    for r in R: os.remove(r[4]); os.remove(r[5])
main()
