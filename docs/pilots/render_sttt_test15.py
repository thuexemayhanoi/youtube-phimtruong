from pathlib import Path
import math, os, subprocess, random, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy.signal import resample_poly, butter, sosfilt
import argparse
parser=argparse.ArgumentParser(description='Render the VN-STTT 15s 2.5D motion preview from repository assets.')
parser.add_argument('--assets', type=Path, default=Path(__file__).resolve().parents[2]/'assets'/'vn-sttt')
parser.add_argument('--out', type=Path, default=Path('outputs/sttt-test15'))
args=parser.parse_args()
ROOT=args.assets.resolve()
OUT=args.out.resolve()
OUT.mkdir(parents=True,exist_ok=True)
WORK=OUT/'work'
WORK.mkdir(exist_ok=True)
W,H,FPS=1280,720,24
DURATION=15
# Original repo art; crop layout panels without including neighboring view or separator.
def plate(name, inner=None):
    im=Image.open(ROOT/name).convert('RGB')
    if inner: 
        p,y=inner
        x0=round(p*im.width/3)+17
        x1=round((p+1)*im.width/3)-17
        h=round((x1-x0)*9/16)
        y=min(y,im.height-h)
        im=im.crop((x0,y,x1,y+h))
    return im.resize((W,H),Image.Resampling.LANCZOS)
shots=[
 (0,36,'vortex','VN-STTT-FX-008.jpg',None),
 (36,82,'water1','VN-STTT-MO-012.jpg',(1,175)),
 (82,120,'water2','VN-STTT-MO-012.jpg',(2,45)),
 (120,158,'earth0','VN-STTT-MO-011.jpg',(0,83)),
 (158,176,'earth1','VN-STTT-MO-011.jpg',(1,105)),
 (176,240,'earth2','VN-STTT-MO-011.jpg',(2,45)),
 (240,278,'mountain','VN-STTT-FX-016.jpg',None),
 (278,360,'clash','VN-STTT-FX-019.jpg',None)]
def g(x,y,cx,cy,sx,sy):
    return np.exp(-.5*((x-cx)/sx)**2-.5*((y-cy)/sy)**2)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
# Mesh distortion uses piecewise-bilinear resampling of the original keyframe.
# Coordinates vary independently for water, cloth/hair, head, forearm/staff and debris.
# This is a 2.5D motion/compositing test, NOT skeletal rig or AI video generation.
gridx=np.array(list(range(0,W,40))+[W],dtype=float)/W
gridy=np.array(list(range(0,H,36))+[H],dtype=float)/H
X,Y=np.meshgrid(gridx,gridy)
PX,PY=np.meshgrid(np.arange(W,dtype=np.float32)/W,np.arange(H,dtype=np.float32)/H)
vign=np.clip(((PX-.5)/.74)**2+((PY-.48)/.85)**2,0,1)**.75
vign=np.uint8(vign*66)
vig=Image.new('RGBA',(W,H),(4,10,18,0));vig.putalpha(Image.fromarray(vign))
# Each field is intentionally local; protect identity/face from large warps.
def field(mode,t,frac):
    x,y=X,Y
    dx=np.zeros_like(x);dy=np.zeros_like(y)
    shift=ease(frac)
    if mode=='vortex':
        cx,cy=.61,.52
        xx=(x-cx); yy=(y-cy)*.64
        r=np.sqrt(xx*xx+yy*yy)
        ang=(.32+.45*frac)*np.exp(-(r/.26)**2)*g(x,y,cx,cy,.39,.24)
        dx+=xx*np.cos(ang)-yy*np.sin(ang)-xx
        dy+=(xx*np.sin(ang)+yy*np.cos(ang)-yy)/.64
        m=g(x,y,.54,.65,.48,.24)
        dx+=.007*m*np.sin(31*y+5*t);dy+=.006*m*np.sin(34*x+7*t)
    elif mode=='water1':
        # Pull the wrist/staff towards the chest and make hair/sleeve blow with gusts.
        m=g(x,y,.20,.55,.14,.33)
        dx+=.014*shift*m+.005*np.sin(3.7*t)*m
        dy+=.029*shift*m
        hair=g(x,y,.38,.49,.14,.18)*(1-g(x,y,.57,.41,.14,.18))
        dx+=.015*hair*np.sin(7*t+11*y);dy+=.010*hair*np.cos(6*t+12*x)
        cloth=g(x,y,.42,.92,.26,.16)
        dx+=.014*cloth*np.sin(5*t+11*y);dy+=.007*cloth*np.cos(5*t+8*x)
        # The water arc rises and flows while the face remains stable.
        a=g(x,y,.25,.18,.31,.28)*(1-g(x,y,.58,.43,.23,.28))
        dx+=.018*a*np.sin(6*t+11*y);dy+=.020*a*np.sin(4*t+15*x)
        head=g(x,y,.57,.38,.07,.18)
        dx+=.003*head*np.sin(2.6*t);dy+=.003*head*np.cos(2.0*t)
    elif mode=='water2':
        a=g(x,y,.28,.46,.24,.55)*(1-g(x,y,.73,.63,.25,.22))
        dx+=.020*a*np.sin(6.5*t+12*y);dy+=.033*a*np.sin(4.3*t+9*x)+.013*a*shift
        grip=g(x,y,.70,.43,.19,.43)
        dx-=.014*shift*grip;dy+=.025*shift*grip
        hair=g(x,y,.45,.78,.16,.19);dx+=.012*hair*np.sin(8*t+11*y)
    elif mode=='earth0':
        head=g(x,y,.47,.35,.10,.23)
        dx+=.004*head*np.sin(2.6*t);dy-=.006*head*shift
        chest=g(x,y,.43,.82,.27,.25)
        dx+=.006*chest*np.sin(4*t);dy+=.006*chest*np.cos(3*t)
        hair=g(x,y,.25,.54,.12,.23)
        dx+=.010*hair*np.sin(7*t+15*y)
    elif mode=='earth1':
        body=g(x,y,.48,.67,.28,.38)
        dx+=.006*body*np.sin(7*t);dy+=.012*body*shift
        hair=g(x,y,.30,.53,.16,.22)
        dx+=.009*hair*np.sin(9*t+12*y)
    elif mode=='earth2':
        staff=g(x,y,.78,.36,.19,.34)
        dx-=.014*shift*staff;dy+=.027*shift*staff
        chest=g(x,y,.60,.89,.26,.21)
        dy-=.006*chest*np.sin(3.4*t);dx+=.006*chest*np.sin(3.0*t)
        rubble=g(x,y,.35,.29,.29,.37)*(1-g(x,y,.64,.77,.31,.30))
        dx+=.012*rubble*np.sin(9*t+10*y);dy+=.040*shift*rubble
    elif mode=='mountain':
        m=g(x,y,.55,.37,.21,.32)
        dy+=.047*shift*m
        falls=g(x,y,.55,.53,.24,.29)
        dx+=.005*falls*np.sin(15*y+4*t);dy+=.009*falls*np.sin(14*x-5*t)
        sky=g(x,y,.45,.13,.48,.17);dx+=.012*sky*shift
        water=g(x,y,.52,.83,.36,.17);dx+=.016*water*np.sin(5*t-17*y)
    elif mode=='clash':
        # opposing crests, turbulent flow and shock of the interaction.
        w=g(x,y,.73,.44,.28,.35)
        d=g(x,y,.34,.30,.25,.22)
        c=g(x,y,.51,.38,.18,.20)
        dx+=.026*w*np.sin(11*y+6*t)+.020*w*shift
        dy+=.022*w*np.sin(13*x+5*t)
        dx+=.020*d*np.sin(8*y-5*t)-.017*d*shift
        dy+=.020*d*np.sin(12*x-7*t)
        dx+=.010*c*np.sin(13*t+20*y);dy+=.010*c*np.cos(11*t+17*x)
        waves=g(x,y,.65,.80,.36,.18);dx+=.014*waves*np.sin(24*y+5*t)
    zoom=.026+(.017 if mode!='clash' else .042)*shift
    shake=0
    if mode=='clash':shake=.012*math.exp(-3*t)
    if mode=='earth2':shake=.003+.006*math.exp(-6*t)
    # overscan protects edges. Motion blur is implemented by streaked particle trails.
    xx=(x-.5)*(1-zoom)+.5+dx+shake*np.sin(49*t)
    yy=(y-.5)*(1-zoom)+.5+dy+shake*.58*np.cos(55*t)
    return np.clip(xx,0,1)*W,np.clip(yy,0,1)*H
def warp(im,mode,t,frac):
    xx,yy=field(mode,t,frac)
    mesh=[]
    for j in range(len(gridy)-1):
        for i in range(len(gridx)-1):
            bbox=(int(round(gridx[i]*W)),int(round(gridy[j]*H)),int(round(gridx[i+1]*W)),int(round(gridy[j+1]*H)))
            coords=(xx[j,i],yy[j,i],xx[j+1,i],yy[j+1,i],xx[j+1,i+1],yy[j+1,i+1],xx[j,i+1],yy[j,i+1])
            mesh.append((bbox,tuple(map(float,coords))))
    return im.transform((W,H),Image.Transform.MESH,mesh,Image.Resampling.BILINEAR)
# Stable particle seeds: actual moving trajectories, not randomized frame-to-frame.
rng=np.random.default_rng(287)
rain=rng.random((230,5))
sp=rng.random((200,6))
rocks=rng.random((135,7))
def overlay_fx(im,mode,t,frac,glob):
    out=im.convert('RGBA')
    fx=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(fx,'RGBA')
    water=mode in ('vortex','water1','water2','clash')
    if water or mode=='mountain':
        k=145 if mode=='vortex' else 190 if mode=='water2' else 110
        if mode=='clash': k=75
        for i,(u,v,s,a,b) in enumerate(rain[:k]):
            depth=.36+.95*s
            xx=(u*W-220*t*depth)%(W+100)-40
            yy=(v*H+690*t*depth)%(H+70)-35
            length=7+21*s
            # Rain in foreground: fine, low contrast, consistent motion.
            alpha=int(20+61*(s*s))
            d.line((xx,yy,xx-5*depth,yy+length),fill=(194,214,219,alpha),width=1 if s<.85 else 2)
    if water:
        for u,v,s,a,b,c in sp[:130 if mode!='clash' else 170]:
            age=(t*.85+u)%1
            if mode=='water1':
                sx=.12*W; sy=.70*H; vx=(.13+.56*v)*W; vy=-(.20+.42*s)*H
            elif mode=='water2':
                sx=.10*W; sy=(.72+.18*v)*H; vx=(.10+.34*v)*W; vy=-(.45+.48*s)*H
            elif mode=='vortex':
                sx=.58*W; sy=.51*H; vx=(v-.5)*W*.65;vy=-(.08+.28*s)*H
            else:
                sx=.63*W; sy=.49*H;vx=(v-.5)*W*.65;vy=-(.08+.36*s)*H
            xx=sx+vx*age+(a-.5)*90;yy=sy+vy*age+180*age*age+(b-.5)*65
            al=int(95*(1-age)*(.4+.6*c))
            sz=.8+2.2*s
            d.line((xx,yy,xx-3*vx/180,yy-3*vy/180),fill=(220,237,235,al),width=max(1,int(sz)))
    if mode.startswith('earth') or mode in ('mountain','clash'):
        count={'earth0':20,'earth1':65,'earth2':115,'mountain':32,'clash':105}[mode]
        for u,v,s,a,b,c,e in rocks[:count]:
            age=(t*.77+u)%1
            if mode=='clash': sx=.48*W;sy=.34*H;vx=(v-.5)*W*.75;vy=-(.10+.38*s)*H
            elif mode=='mountain':sx=.52*W;sy=.49*H;vx=(v-.5)*W*.40;vy=-(.04+.22*s)*H
            else:sx=.27*W;sy=.86*H;vx=(v-.5)*W*.55;vy=-(.40+.67*s)*H
            x=sx+vx*age+(a-.5)*W*.22;y=sy+vy*age+180*age*age+(b-.5)*60
            rad=1.0+s*s*9
            alpha=int((1-age)*(.55+.45*c)*175)
            if rad<3:
                d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=(122,101,78,alpha))
            else:
                angle=e*math.tau+t*2.8
                points=[(x+rad*(.65+.35*math.sin(j*5+e*15))*math.cos(angle+j*1.26),y+rad*(.65+.35*math.sin(j*5+e*15))*math.sin(angle+j*1.26)) for j in range(5)]
                d.polygon(points,fill=(48+int(24*c),42+int(19*c),34+int(12*c),alpha))
                d.line((points[0],points[1],points[2]),fill=(159,127,84,alpha//2),width=1)
    # Soft lens exposure on the collision; no hard neon overlays.
    flash=0
    if mode=='water2':
        flash=.20*math.exp(-90*(t-.16)**2)+.11*math.exp(-120*(t-1.26)**2)
    if mode=='earth1':flash=.12*math.exp(-62*(t-.28)**2)
    if mode=='earth2':flash=.15*math.exp(-36*(t-.06)**2)
    if mode=='clash':flash=.32*math.exp(-24*(t-.10)**2)+.12*math.exp(-34*(t-.65)**2)
    if mode=='vortex':flash=.14*math.exp(-95*(t-.64)**2)
    out=Image.alpha_composite(out,fx)
    if flash>0.002:
        out=Image.blend(out,Image.new('RGBA',(W,H),(232,238,241,255)),flash)
    out=Image.alpha_composite(out,vig)
    # Tight last fade after the action; no repeated frames.
    if glob>14.68:
        out=Image.blend(out,Image.new('RGBA',(W,H),(0,0,0,255)),ease((glob-14.68)/.32))
    return out.convert('RGB')
# Actual original repo audio ambiences, layered with original non-musical impacts.
sr=48000; n=int(sr*DURATION); at=np.arange(n)/sr
def read_sound(num):
    path=ROOT/f'VN-STTT-AU-{num}-ambience.wav'
    with wave.open(str(path),'rb') as w:
        pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
        if w.getnchannels()>1:pcm=pcm.reshape(-1,w.getnchannels()).mean(1)
        rate=w.getframerate()
    from math import gcd
    k=gcd(rate,sr); y=resample_poly(pcm,sr//k,rate//k).astype(np.float32)
    if len(y)<n:y=np.tile(y,(n+len(y)-1)//len(y))
    return y[:n]/(np.sqrt(np.mean(y[:n]**2))+1e-7)
def env(a,b,fade=.4):
    return np.clip((at-a)/fade,0,1)*np.clip((b-at)/fade,0,1)
rainau=read_sound('001')*.075
waterau=read_sound('002')*(.075*env(0,5.2,.45)+.045*env(9.4,15,.65))
rockau=read_sound('004')*(.050*env(4.6,10.2,.5)+.036*env(10.0,15,.4))
audio=.65*(rainau+waterau+rockau)
# SFX are noise and low-frequency impulses, not music.
arng=np.random.default_rng(123)
def impact(t0,gain,decay):
    x=np.maximum(at-t0,0)
    mask=(at>=t0)*np.exp(-x/decay)
    noise=arng.normal(0,1,n)
    lo=sosfilt(butter(2,170,fs=sr,output='sos'),noise)
    hi=sosfilt(butter(2,[280,2500],btype='bandpass',fs=sr,output='sos'),noise)
    # broad impact rumble avoids a musical tone
    lo/=np.std(lo)+1e-7;hi/=np.std(hi)+1e-7
    return gain*mask*(.48*lo+.20*hi*np.exp(-x/.19))
for t0,gain,de in [(0.16,.15,.5),(3.42,.10,.38),(5.0,.13,.6),(7.32,.18,.54),(10,.17,.55),(11.58,.24,.82)]:
    audio+=impact(t0,gain,de)
audio*=env(0,15,.22)
# modest stereo separation via 13ms offset; normalize the final mix via FFmpeg.
dly=int(sr*.013);right=.79*audio+.21*np.roll(audio,dly);left=audio
mix=np.stack([left,right],axis=1)
mix/=max(1,np.max(np.abs(mix))/.86)
wav=WORK/'mix.wav'
with wave.open(str(wav),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
# Render each 24fps frame into FFmpeg directly, no frame duplication/interpolation.
tmp=WORK/'picture.mp4'
enc=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-threads','4','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
for a,b,mode,name,crop in shots:
    im=plate(name,crop)
    # color continuity: cold storm tones; earth retains warm backlight.
    im=ImageEnhance.Color(im).enhance(.88 if mode.startswith('water') or mode=='vortex' else .92)
    for fr in range(a,b):
        frac=(fr-a)/max(1,b-a-1);t=(fr-a)/FPS
        frame=overlay_fx(warp(im,mode,t,frac),mode,t,frac,fr/FPS)
        if fr in [12,49,105,142,190,255,302,334]:frame.save(WORK/f'check-{fr:03d}.jpg',quality=92)
        enc.stdin.write(frame.tobytes())
    print('Rendered',mode,a,b,flush=True)
enc.stdin.close()
if enc.wait(): raise SystemExit("FFmpeg render error")
out=OUT/'SON-TINH-THUY-TINH-TEST-15S.mp4'
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(tmp),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=8','-ar','48000','-ac','2','-c:a','aac','-b:a','160k','-t','15','-movflags','+faststart',str(out)],check=True)
print('Saved',out,flush=True)
