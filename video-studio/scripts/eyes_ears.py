"""Eyes and ears: read a video's picture and sound on ONE timeline (how an edit moves against its music).
python eyes_ears.py in.mp4 --out out/dir [--from s] [--to s] [--win 6]     -> page_XX.jpg (look at them) + read.txt (events)
python eyes_ears.py --selftest
Rows: frames | cuts + flash | SPEED of motion | ZOOM (up = push in) + SPIN | loudness | spectrogram | kick / snare / melody-note ticks.
Limits: it measures, it does not hear. Mood, taste and lyrics still need a person (or a model that takes video)."""
import subprocess as sp,numpy as np,sys,os,argparse
from PIL import Image,ImageDraw
SR=22050; FPS=30; GW,GH=96,54
def raw(c): return sp.run(['ffmpeg','-v','error',*c],stdout=sp.PIPE).stdout
def eyes(g):
    """per frame: speed (share of width per s), zoom (% per s), spin (deg per s), light, cut strength"""
    n=len(g); g=g.astype(np.float32); light=g.mean((1,2)); y,x=np.mgrid[0:GH,0:GW].astype(np.float32); x-=GW/2; y-=GH/2
    S=np.zeros(n);Z=np.zeros(n);R=np.zeros(n);C=np.zeros(n); hist=np.array([np.histogram(f,16,(0,256))[0] for f in g])/(GW*GH)
    for i in range(1,n):
        a,b=g[i-1],g[i]; m=(a+b)/2; gy,gx=np.gradient(m); d=a-b
        A=np.stack([gx,gy,gx*x+gy*y,gx*-y+gy*x],-1).reshape(-1,4); w=(np.abs(A[:,0])+np.abs(A[:,1])>2)           # small-motion fit: shift, zoom, spin
        if w.sum()>50:
            p=np.linalg.lstsq(A[w].T@A[w]+np.eye(4)*1e-2,A[w].T@d.reshape(-1)[w],rcond=None)[0]; Z[i]=p[2]*FPS*100; R[i]=np.degrees(p[3])*FPS
        S[i]=np.abs(d).sum()/(np.hypot(gx,gy).sum()+1e3)/GW*FPS; C[i]=np.abs(hist[i]-hist[i-1]).sum()/2+np.abs(d).mean()/90
    med=np.array([np.median(np.r_[C[max(0,i-6):i],C[i+1:i+7]]) for i in range(n)]); cut=[i for i in range(1,n) if C[i]>.42 and C[i]>3*med[i] and C[i]==C[max(0,i-3):i+4].max()]
    lm=np.array([np.median(light[max(0,i-15):i+16]) for i in range(n)]); fl=[i for i in range(1,n) if light[i]-lm[i]>38 and light[i]==light[max(0,i-5):i+6].max()]
    for c in cut: S[c]=Z[c]=R[c]=0
    return S,Z,R,light,cut,fl
def ears(a):
    h=SR//100; w=1024; k=(len(a)-w)//h
    if k<50: return None
    M=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,w)[::h][:k]*np.hanning(w))); f=np.fft.rfftfreq(w,1/SR)
    def on(lo,hi,th):
        e=np.log1p(M[:,(f>=lo)&(f<hi)]); d=np.r_[np.zeros(4),np.maximum(0,e[4:]-e[:-4]).mean(1)];       # rise per pitch, so a held bass can't hide a kick
        d/=np.percentile(d,99.7)+1e-9
        return [(round((i*h+w/2)/SR-.02,3),round(float(min(d[i],1)),2)) for i in range(6,k-6) if d[i]>th and d[i]==d[i-6:i+7].max()]
    rms=np.sqrt((M**2).sum(1)); return dict(spec=np.log1p(M),f=f,kick=on(30,150,.4),snare=on(1500,6000,.45),note=on(200,1400,.4),loud=rms/np.percentile(rms,99.5))
def tempo(E):
    e=np.log1p(np.exp(E['spec'])-1).sum(1); d=np.maximum(0,np.diff(e)); d-=d.mean(); c=np.correlate(d,d,'full')[len(d)-1:]; L=np.arange(30,86); return 6000/(L[np.argmax(c[L]/(len(d)-L))])
def selftest():
    rng=np.random.default_rng(1); T=np.array(Image.fromarray((rng.random((20,36))*255).astype(np.uint8)).resize((960,540),Image.BICUBIC))
    fr=[np.asarray(Image.fromarray(T).transform((GW,GH),Image.EXTENT,(480-300/z,270-168/z,480+300/z,270+168/z),Image.BILINEAR)) for z in 1.006**np.arange(30)]
    S,Z,R,l,c,fl=eyes(np.array(fr+[255-f for f in fr])); assert 12<np.median(Z[2:28])<24,Z[2:28]; assert c==[30],c
    a=np.zeros(SR*6); t=np.arange(2000)/SR; [a.__setitem__(slice(int(s*SR),int(s*SR)+2000),np.sin(2*np.pi*60*t)*np.exp(-t*30)) for s in np.arange(.5,5.5,.5)]
    k=[x for x,_ in ears(a+rng.normal(0,1e-3,len(a)))['kick']]; assert len(k)==10 and np.abs(np.array(k)-np.arange(.5,5.5,.5)).max()<.03,k; print('ok')
def main():
    p=argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('--out',default='out/eyes'); p.add_argument('--from',dest='a',type=float,default=0); p.add_argument('--to',type=float,default=1e9); p.add_argument('--win',type=float,default=6); o=p.parse_args(); os.makedirs(o.out,exist_ok=True)
    T=['-ss',str(o.a),'-t',str(o.to-o.a)] if o.to<1e9 else ['-ss',str(o.a)]; w,h=map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',o.src],text=True).strip().strip(',').split(',')[:2]); fh=126; fw=round(fh*w/h/2)*2
    big=np.frombuffer(raw([*T,'-i',o.src,'-vf',f'fps={FPS},scale={fw}:{fh}','-f','rawvideo','-pix_fmt','rgb24','-']),np.uint8).reshape(-1,fh,fw,3); g=np.array([np.asarray(Image.fromarray(f).convert('L').resize((GW,GH),Image.BOX)) for f in big])
    S,Z,R,li,cut,fl=eyes(g); au=np.frombuffer(raw([*T,'-i',o.src,'-ac','1','-ar',str(SR),'-f','f32le','-']),np.float32); E=ears(au) if len(au) else None
    out=[f'{o.src}  {len(big)/FPS:.1f}s  cuts {len(cut)}  flashes {len(fl)}']; H=np.array(sorted(t for q in('kick','snare') for t,_ in E[q])) if E else np.array([])
    if E: out.append(f'tempo ~{tempo(E):.0f} bpm (or half/double)  kicks {len(E["kick"])}  snares {len(E["snare"])}')
    zp=[i for i in range(3,len(Z)-3) if abs(Z[i])>60 and abs(Z[i])==np.abs(Z[i-3:i+4]).max()]; sp_=np.convolve(S,np.ones(3)/3,'same'); burst=[i for i in range(6,len(S)-6) if sp_[i]==sp_[i-6:i+7].max() and sp_[i]>2.2*np.median(sp_[max(0,i-25):i+26])+.05]
    near=lambda t:(round(1000*(t-H[np.abs(H-t).argmin()])) if len(H) else None); ev=sorted([(i/FPS,'CUT') for i in cut]+[(i/FPS,'FLASH') for i in fl]+[(i/FPS,f'ZOOM {"in" if Z[i]>0 else "out"} {abs(Z[i]):.0f}%/s') for i in zp]+[(i/FPS,'SPEED BURST') for i in burst])
    for nm in('CUT','FLASH','ZOOM','SPEED'):
        t=[x for x,k in ev if k.startswith(nm)]
        if t and len(H): d=np.array([abs(near(x)) for x in t]); q=np.mean([(np.abs(H-u).min()<.05) for u in np.random.default_rng(0).uniform(0,len(big)/FPS,3000)]); K=np.array([x for x,_ in E['note']]) if E['note'] else np.array([-9.]); rn=np.random.default_rng(0).uniform(0,len(big)/FPS,3000); hn=lambda v:100*np.mean([np.abs(K-u).min()<=.06 for u in v]); out.append(f'{nm}: {len(t)} | on a drum {100*np.mean(d<=50):.0f}% (chance {100*q:.0f}%) | on a melody note {hn(t):.0f}% (chance {hn(rn):.0f}%)')
    out+=[f'{o.a+t:7.2f}  {k:18} drum {near(t):+d} ms' if len(H) else f'{o.a+t:7.2f}  {k}' for t,k in ev]; open(o.out+'/read.txt','w').write('\n'.join(out)); print('\n'.join(out[:7]))
    WW=1900; cols=max(1,WW//(fw+2)); rows=2; n=int(np.ceil(len(big)/FPS/o.win))
    for pg in range(n):
        t0=pg*o.win; X=lambda t:int((t-t0)/o.win*WW); im=Image.new('RGB',(WW,rows*(fh+14)+560),(14,14,18)); d=ImageDraw.Draw(im); N=cols*rows
        for q in range(N):
            t=t0+(q+.5)*o.win/N; i=int(t*FPS)
            if i<len(big): x,y=(q%cols)*(fw+2),(q//cols)*(fh+14); im.paste(Image.fromarray(big[i]),(x,y+12)); d.text((x+2,y),f'{o.a+t:.2f}',fill=(255,220,90))
        y0=rows*(fh+14)+6; i0=int(t0*FPS); i1=min(len(big),int((t0+o.win)*FPS))
        def curve(v,y,hh,col,mx,mid=False):
            pts=[(X(i/FPS),y+(hh/2 if mid else hh)-np.clip(v[i]/mx,-1,1)*(hh/2 if mid else hh)) for i in range(i0,i1)]
            if len(pts)>1: d.line(pts,fill=col,width=2)
        d.text((4,y0),'SPEED',fill=(120,220,255)); curve(sp_,y0,100,(120,220,255),max(.3,np.percentile(sp_,98))); d.text((4,y0+110),'ZOOM (green, up = in)  SPIN (pink)',fill=(120,255,140)); d.line((0,y0+165,WW,y0+165),fill=(60,60,60)); curve(R,y0+110,110,(255,120,200),120,True); curve(Z,y0+110,110,(120,255,140),200,True)
        d.text((4,y0+226),'LIGHT (yellow)  LOUD (white)',fill=(255,240,120)); curve(li,y0+226,80,(255,240,120),255)
        if E:
            pts=[(X(j/100),y0+306-80*min(1,E['loud'][j])) for j in range(int(t0*100),min(len(E['loud']),int((t0+o.win)*100)))]; len(pts)>1 and d.line(pts,fill=(240,240,240),width=2)
            s=E['spec'][int(t0*100):int((t0+o.win)*100)].T; u=np.geomspace(2,400,120).astype(int); s=s[u][::-1]; s=(255*np.clip(s/(E['spec'].max()*.8),0,1)).astype(np.uint8); im.paste(Image.fromarray(s).resize((max(1,int(WW*s.shape[1]/(o.win*100))),170)),(0,y0+314))
            for nm,col,yy in(('kick',(255,80,80),y0+486),('snare',(90,170,255),y0+504),('note',(190,255,120),y0+522)):
                d.text((4,yy),nm,fill=col)
                for t,v in E[nm]:
                    if t0<=t<t0+o.win: d.line((X(t),yy,X(t),yy+15),fill=col,width=4 if v>.7 else 2); nm!='note' and d.line((X(t),y0,X(t),y0+306),fill=tuple(c//4 for c in col))
        for i in cut:
            if i0<=i<i1: d.line((X(i/FPS),y0,X(i/FPS),y0+534),fill=(255,255,255),width=2)
        for i in fl:
            if i0<=i<i1: d.ellipse((X(i/FPS)-5,y0-4,X(i/FPS)+5,y0+6),fill=(255,240,60))
        for s_ in range(int(o.win)+1): d.text((X(t0+s_)+2,y0+538),f'{o.a+t0+s_:.0f}s',fill=(160,160,160))
        im.save(f'{o.out}/page_{pg:02}.jpg',quality=88)
    print(n,'pages in',o.out)
if __name__=='__main__': selftest() if '--selftest' in sys.argv else main()
