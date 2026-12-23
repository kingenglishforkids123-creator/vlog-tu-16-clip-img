import subprocess,sys,json,os,re,array,math
v=sys.argv[1]; W=f'w{v}'; os.makedirs(W,exist_ok=True); SR=16000
# shot: clip,in,max source len,extra
def S(c,i,m,**k): return dict(clip='IMG_'+c,**{'in':i},m=m,**k)
# line: file, lead gap, [(shot, [captions])...]
LN=[('m',1,.25,[(S('8233',84.9,3.4),['{Ba tui} có nuôi|mấy con vịt.']),(S('8232',3.2,3.5,trans='smoothleft'),['Chiều chiều|{ba cho ăn},']),(S('8234',57,4,push=.03),['sáng ra là|{đẻ mấy trứng} liền hà.'])]),
('r',1,.4,[(S('8218',1.2,4.75,trans='smoothup'),['Kế bên nhà|là {ruộng lúa},','xanh mướt,|{mát con mắt} luôn.'])]),
('r',2,.4,[(S('8231',.05,1.06,gain=None,push=.05,trans='smoothleft'),['Sau nhà trồng|mấy {cây ổi, cây mận}.']),(S('8227',.05,2.6,gain=None,push=.04),['Nay tui {ra thăm} nè.'])]),
('m',3,.35,[(S('8213',.4,2.6,trans='zoomin',push=.04),['Cây sơ ri|bông {hồng hồng},']),(S('8211',.12,1.5,gain=None),['trái thì còn|{xanh lè} hà.']),(S('8223',.3,3.7,trans='smoothleft'),['Bông mận nó|{xù xù} vậy đó,']),(S('8221',.1,1.55,gain=None,push=.06),['mà ra trái {đỏ au}.'])]),
('m',4,.35,[(S('8224',1.2,2.55,gain=None,trans='smoothup',push=.03),['{Ngó lên} coi,']),(S('8226',9.2,3.2),['bọc túi|{đầy nhóc} luôn.']),(S('8225',3.2,4),['Hổng bọc là sâu|nó {ăn hết trơn}.'])]),
('r',3,.4,[(S('8228',.1,2.6,trans='smoothleft',push=.05),['Mít thì phải {bọc túi}|lại cẩn thận.'])]),
('r',4,.35,[(S('8229',.05,2.0,push=.05),['Trái này {bự dữ thần}.'])]),
('r',5,.4,[(S('8230',.2,4,gain=None,trans='zoomin'),['Ý trời, trái này|{nứt banh} luôn rồi!'])]),
('m',6,.4,[(S('8227',4.2,2.3,trans='smoothleft'),['{Tới cây ổi} rồi.']),(S('8199',3.8,3.2),['Để tui lựa mấy trái|{ngon ngon} hái vô.'])]),
('m',7,1.55,[(S('8200',.1,3.45,hold=True),['{Một trái} nè.'])]),('m',8,0,None),
('m',9,0,[(S('8202',.03,.77,real=.42,hold=True,push=.04),['{Ba trái}.'])]),
('m',10,0,[(S('8204',.1,1.65,real=.9,hold=True,push=.04),['{Bốn trái},|đã luôn!'])]),
('m',11,.4,[(S('8205',.1,1.36,gain=None,trans='smoothleft'),['Mận {chín đỏ}|quá trời,']),(S('8206',.1,1.65,real=1.1,hold=True,push=.04),['bẻ luôn {một chùm}.']),(S('8208',.05,1.7,real=1.2,hold=True,push=.04),['{Đầy mẹt} rồi,','đem vô {cả nhà} ăn.'])]),
('m',12,.4,[(S('8210',.1,2.0,gain=None,trans='zoomin',push=.04),['Bà con thích {ổi hay mận},|tui hái cho!'])])]
syl=lambda x:len(re.sub('[{}]','',x).replace('|',' ').split())
def load(k,n):
    f=f'{W}/{k}{n}.wav'; cut='silenceremove=start_periods=1:start_threshold=-45dB'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{k}{v}/{n:02d}.mp3','-af',f'{cut},areverse,{cut},areverse,aresample=48000',f],check=True)
    a=array.array('h',subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','s16le','-'])); h=SR//100
    e=[20*math.log10(1+math.sqrt(sum(x*x for x in a[i:i+h])/h)) for i in range(0,len(a)-h,h)]
    return f,len(a)/SR,e
def bounds(e,d,ph):
    w=[syl(x)+.7 for x in ph]; T=sum(w); out=[]; acc=0
    for q in w[:-1]:
        acc+=q; c=acc/T*d; best=None
        for i in range(max(8,int((c-.6)*100)),min(len(e)-8,int((c+.6)*100))):
            z=sum(e[i-5:i+5])/10+ 14*abs(i/100-c)
            if best is None or z<best[0]: best=(z,i/100)
        out.append(best[1]); print(f'    ngat ~{c:.2f} -> {best[1]:.2f}s ({sum(e[int(best[1]*100)-5:int(best[1]*100)+5])/10:.0f}dB)')
    return out
t=0; vo=[]; shots=[]; cuts=[]; cap=[]; pops=[]; drop={9:.37,10:.42}
for k,n,gap,sh in LN:
    f,d,e=load(k,n)
    if n==8 and k=='m': a=max(t+.3,cuts[-1]+.17+2.0); cap.append((len(shots)-1,a,a+d,'{Hai trái}.')); pops.append((a,1)); vo.append((f,a)); t=a+d; continue
    if k=='m' and n in drop: c=max(t+.25,cuts[-1]+1.35); a=c+drop[n]
    else: a=t+gap; c=a-.14 if n!=7 else a-.3
    if n==7: cuts.append(t+.02); shots.append(S('8201',.9,1.8))
    ph=[x for _,p in sh for x in p]; b=[0]+bounds(e,d,ph)+[d]; j=0
    for m,(s,p) in enumerate(sh):
        cuts.append((c if m==0 else a+b[j]-(.22 if s.get('hold') else .04)) if shots else 0); shots.append(s)
        for x in p: cap.append((len(shots)-1,a+b[j],a+b[j+1],x)); j+=1
    if n in(7,9,10) and k=='m': pops.append((a,{7:0,9:2,10:3}[n]))
    vo.append((f,a)); t=a+d; print(k,n,f'{a:.2f}-{t:.2f}')
end=t+.85; X=10; F=30
st=[0]+[round(c*F)-X//2 for c in cuts[1:]]+[round(end*F)-X]
P=json.load(open('plan_n.json')); P['shots']=[]
for i,s in enumerate(shots):
    s=dict(s); m=s.pop('m'); n=st[i+1]+X-st[i]-(X if s.get('hold') and i else 0); o=n/F; s['out']=o; s['len']=min(m,o)
    if o<=m+.01: s.pop('real',None); s['len']=o
    s['texts']=[[a-st[i]/F-.04,min(b+.12,(st[i+1]+X)/F)-st[i]/F,x] for q,a,b,x in cap if q==i]
    print(s['clip'][-4:],f"cat {cuts[i]:.2f} dai {o:.2f}s",f"cham x{o/m:.1f}" if o>m else ''); P['shots'].append(s)
json.dump(P,open(f'plan_{v}.json','w'),ensure_ascii=False); json.dump(dict(vo=vo,pops=pops,end=end),open(f'{W}/mix.json','w'))
