from pathlib import Path
import math, random, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
FRAMES = OUT / "frames"
CLIPS = OUT / "clips"
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)
CLIPS.mkdir(exist_ok=True)
W, H = 720, 1280
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"

SCENES = [
 (0,5.10,"Three in the morning...\nnever go beneath this tree.","hook"),
 (5.10,10.12,"There was a village...\nwhere no one dared climb.","village"),
 (10.12,14.22,"They said a Brahmarakshas\nlived in the old peepal tree.","legend"),
 (14.22,20.64,"Ramu believed it was superstition.\nHe set out with a lantern...","ramu"),
 (20.64,24.58,"Searching for treasure\nin the ruined haveli.","haveli"),
 (24.58,30.20,"Then an Aghori blocked his path...\nfrom the cremation ground.","aghori"),
 (30.20,38.65,"Once a learned Brahmin...\nnow his soul finds no release.","spirit"),
 (38.65,44.65,"The Aghori chanted a mantra...\nbut Ramu turned around.","chant"),
 (44.65,51.17,"It was not in the tree...\nit stood right behind him.","reveal"),
 (51.17,59.09,"By morning, only the lantern remained...\nand a new shadow hung.","morning"),
 (59.09,63.19,"Even today, at night...\nit waits for someone.","ending"),
]

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

def box(d, xy, fill, outline=None, width=1):
    d.rectangle(xy, fill=fill, outline=outline, width=width)

def person(d,x,y,s=1,shirt=(75,95,117),skin=(175,133,101),hood=False,arms="down"):
    # Chunky toy-like avatar: squared limbs, simple face, no trademark assets.
    if hood:
        box(d,(x-23*s,y-106*s,x+23*s,y-60*s),(23,25,34))
    box(d,(x-18*s,y-100*s,x+18*s,y-64*s),skin)
    # eyes and mouth face the viewer
    box(d,(x-10*s,y-88*s,x-5*s,y-83*s),(20,20,23)); box(d,(x+5*s,y-88*s,x+10*s,y-83*s),(20,20,23))
    box(d,(x-5*s,y-73*s,x+5*s,y-70*s),(45,26,29))
    box(d,(x-23*s,y-61*s,x+23*s,y-14*s),shirt)
    if arms=="raised":
        box(d,(x-36*s,y-85*s,x-23*s,y-30*s),shirt); box(d,(x+23*s,y-85*s,x+36*s,y-30*s),shirt)
    elif arms=="point":
        box(d,(x+23*s,y-56*s,x+63*s,y-44*s),shirt)
    else:
        box(d,(x-34*s,y-55*s,x-22*s,y-17*s),shirt); box(d,(x+22*s,y-55*s,x+34*s,y-17*s),shirt)
    box(d,(x-22*s,y-15*s,x-3*s,y+27*s),(42,44,51)); box(d,(x+3*s,y-15*s,x+22*s,y+27*s),(42,44,51))

def tree(d,cx,ground,scale=1,dead=False):
    bark=(49,39,37) if dead else (54,50,43)
    box(d,(cx-31*scale,ground-280*scale,cx+35*scale,ground),bark)
    for dx,dy,ex,ey in [(-10,-210,-175,-355),(8,-205,168,-375),(-7,-158,-165,-260),(15,-170,184,-285),(-2,-255,-95,-420),(10,-248,100,-435)]:
        d.line((cx+dx*scale,ground+dy*scale,cx+ex*scale,ground+ey*scale),fill=bark,width=max(5,int(15*scale)))
    col=(28,41,39) if dead else (23,51,43)
    for ox,oy,r in [(-150,-355,93),(-72,-410,108),(40,-395,123),(148,-355,105),(-195,-275,78),(195,-265,82),(-65,-300,110),(78,-285,115)]:
        rr=r*scale
        d.ellipse((cx+(ox*scale)-rr,ground+oy*scale-rr,cx+ox*scale+rr,ground+oy*scale+rr),fill=col)

def base(kind):
    palettes={"morning":((17,24,35),(111,75,71)),"ending":((7,10,19),(22,29,38)),"reveal":((5,7,15),(34,29,43))}
    top,bot=palettes.get(kind,((8,12,23),(36,38,45)))
    im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        t=y/(H-1); c=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
        for x in range(W): p[x,y]=c
    d=ImageDraw.Draw(im,"RGBA")
    random.seed(12)
    for _ in range(100):
        x=random.randint(0,W); y=random.randint(55,740); r=random.choice([1,1,2]); d.ellipse((x-r,y-r,x+r,y+r),fill=(220,224,210,random.randint(40,130)))
    d.ellipse((520,115,625,220),fill=(204,196,174,185))
    d.rectangle((0,965,W,H),fill=(13,17,20,255))
    # distant village roofs
    for x in (20,155,500,625):
        box(d,(x,825,x+100,1005),(25,27,32)); d.polygon([(x-12,825),(x+48,776),(x+112,825)],fill=(22,23,29))
        box(d,(x+35,875,x+52,919),(157,102,57,150))
    if kind in ("hook","legend","reveal","ending","morning","spirit","chant"):
        tree(d,365,1010,1.05,dead=(kind=="morning"))
    # soft fog banks
    fog=Image.new("RGBA",(W,H)); fd=ImageDraw.Draw(fog)
    for yy in (760,900,1055):
        fd.ellipse((-110,yy-46,830,yy+66),fill=(176,183,179,24))
    im=Image.alpha_composite(im.convert("RGBA"),fog.filter(ImageFilter.GaussianBlur(30)))
    return im

def lantern(d,x,y):
    d.ellipse((x-44,y-44,x+44,y+44),fill=(255,166,69,40))
    d.rectangle((x-14,y-23,x+14,y+25),fill=(230,156,66),outline=(40,32,25),width=4)
    d.rectangle((x-8,y-17,x+8,y+18),fill=(255,225,146))
    d.arc((x-12,y-37,x+12,y-12),180,360,fill=(38,34,31),width=4)

def make_scene(caption,kind,index):
    im=base(kind); d=ImageDraw.Draw(im,"RGBA")
    if kind in ("ramu","haveli"):
        # broken mansion silhouette
        for x,y,w,h in [(400,630,255,340),(442,560,100,70),(505,650,90,280)]:
            box(d,(x,y,x+w,y+h),(30,29,33));
        d.polygon([(385,636),(455,580),(540,634)],fill=(27,26,31)); d.rectangle((518,700,557,773),fill=(7,9,15))
        person(d,250,1000,1.45,(58,86,111)); lantern(d,305,905)
    elif kind=="village":
        tree(d,400,1020,1.25)
        for x in (100,570):
            d.ellipse((x-55,825,x+55,940),fill=(11,13,18,240))
    elif kind in ("aghori","chant"):
        person(d,220,1010,1.6,(69,48,54),hood=True,arms="raised" if kind=="chant" else "point")
        person(d,495,1010,1.35,(68,91,113)); lantern(d,500,921)
        for x in range(140,600,60):
            d.arc((x,720,x+28,780),180,340,fill=(171,121,166,140),width=3)
    elif kind=="spirit":
        # pale scholar spirit under the branches
        tree(d,360,1010,1.1)
        person(d,360,980,1.7,(178,174,157),skin=(189,185,165),hood=True,arms="raised")
        d.ellipse((315,770,405,865),outline=(193,196,181,110),width=5)
    elif kind=="reveal":
        tree(d,510,1015,1.05)
        person(d,355,1010,1.4,(63,83,101)); lantern(d,291,925)
        # looming black silhouette just behind Ramu
        d.ellipse((320,693,438,812),fill=(3,4,9)); d.rectangle((327,790,431,1020),fill=(3,4,9))
        d.ellipse((350,745,364,758),fill=(174,35,43)); d.ellipse((392,745,406,758),fill=(174,35,43))
    elif kind=="morning":
        tree(d,370,1015,.95,dead=True); lantern(d,370,955)
        d.ellipse((334,706,407,785),fill=(7,9,14,250)); d.rectangle((343,774,398,980),fill=(7,9,14,245))
    elif kind=="ending":
        tree(d,360,1025,1.3)
        d.ellipse((325,690,393,757),fill=(2,3,8)); d.rectangle((327,744,392,1000),fill=(2,3,8))
        d.ellipse((345,718,355,728),fill=(182,37,42)); d.ellipse((369,718,379,728),fill=(182,37,42))
    else:
        tree(d,360,1020,1.1)
    # top film label + caption panel
    d.rounded_rectangle((35,38,260,83),radius=12,fill=(0,0,0,105),outline=(208,168,105,110),width=1)
    d.text((52,48),"PEEPAL TREE  •  3:00 AM",font=font(17,True),fill=(235,207,157,235))
    d.rounded_rectangle((42,1064,678,1215),radius=20,fill=(5,7,12,220),outline=(195,164,119,145),width=2)
    lines=caption.split("\n"); f=font(30,True)
    for j,line in enumerate(lines):
        bb=d.textbbox((0,0),line,font=f,stroke_width=1); tw=bb[2]-bb[0]
        d.text(((W-tw)//2,1094+j*48),line,font=f,fill=(248,242,228),stroke_width=2,stroke_fill=(0,0,0,210))
    # dark vignette
    vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
    for k in range(70):
        inset=k*4
        vd.rectangle((inset,inset,W-inset,H-inset),outline=max(0,75-k//2),width=8)
    shade=Image.new("RGBA",(W,H),(0,0,0,0)); shade.putalpha(vig.filter(ImageFilter.GaussianBlur(28)))
    im=Image.alpha_composite(im,shade).convert("RGB")
    path=FRAMES/f"scene_{index:02d}.jpg"; im.save(path,quality=93); return path

def main():
    audio=Path(r"D:\home_Data\Downloads\ElevenLabs_2026-12-13T17_34_26_Victor - Halloween Horror Calm Narrator_pvc_sp110_s50_sb75_se0_b_m2.mp3")
    if not audio.exists(): raise SystemExit(f"Audio not found: {audio}")
    ffmpeg=shutil.which("ffmpeg") or "ffmpeg"
    made=[]
    for i,(start,end,caption,kind) in enumerate(SCENES):
        dur=end-start; image=make_scene(caption,kind,i); clip=CLIPS/f"scene_{i:02d}.mp4"
        frames=round(dur*25)
        vf=f"zoompan=z='min(zoom+0.00018,1.035)':d={frames}:s={W}x{H}:fps=25,format=yuv420p"
        subprocess.run([ffmpeg,"-y","-loop","1","-i",str(image),"-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","21",str(clip)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        made.append(clip)
        print(f"Rendered scene {i+1}/{len(SCENES)}")
    listing=OUT/"concat.txt"
    listing.write_text("\n".join(f"file '{p.as_posix()}'" for p in made),encoding="utf-8")
    silent=OUT/"visuals.mp4"
    subprocess.run([ffmpeg,"-y","-f","concat","-safe","0","-i",str(listing),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(silent)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    final=OUT/"peepal_tree_roblox_horror_short.mp4"
    subprocess.run([ffmpeg,"-y","-i",str(silent),"-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(final)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    shutil.copy2(audio,OUT/"voiceover_original.mp3")
    print(f"DONE {final} ({final.stat().st_size:,} bytes)")

if __name__=="__main__": main()
