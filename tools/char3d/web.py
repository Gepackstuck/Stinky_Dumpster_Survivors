import glob, base64, io, os
from PIL import Image
d='tools/_preview/char3d/'
cast={'squid':('Кальмар',[('idle','Стоит'),('smoke','Затяжка'),('drink','Пьёт'),('walk','Ходьба'),('dash','Рывок'),('hurt','Получил'),('death','Смерть'),('turn','Облёт')]),
      'hobo':('Вася-бомж',[('idle','Стоит'),('drink','Пьёт'),('walk','Ходьба'),('dash','Рывок'),('hurt','Получил'),('death','Смерть'),('turn','Облёт')]),
      'bruiser':('Амбал',[('idle','Стоит'),('walk','Ходьба'),('attack','Удар'),('hurt','Получил'),('death','Смерть'),('turn','Облёт')]),
      'chaser':('Муха',[('walk','Летит'),('attack','Укус'),('hurt','Получила'),('death','Смерть'),('turn','Облёт')]),
      'hamster':('Мега-хомяк (босс)',[('walk','Идёт'),('spit','Плевок'),('slam','Прыжок пузом'),('roll','Катится'),('rage','Ярость'),('hurt','Получил'),('death','Смерть'),('turn','Облёт')])}
scratch=os.environ['ORCA_CHAT_SCRATCH_DIR']
for f in glob.glob(os.path.join(scratch,'char3d-*-4b2a.html')): os.remove(f)
for who,(name,anims) in cast.items():
    for colors,step,scale in ((64,2,1.0),(40,2,1.0),(40,3,1.0),(32,3,0.82),(24,4,0.75),(20,5,0.7)):
        cards=[]
        for a,title in anims:
            files=sorted(glob.glob(d+'%s_%s_*.png'%(who,a)))[::step]
            frames=[Image.open(f).convert('RGB') for f in files]
            if scale!=1.0: frames=[f.resize((int(f.width*scale),int(f.height*scale)),Image.NEAREST) for f in frames]
            pal=Image.new('RGB',(frames[0].width,frames[0].height*4))
            for i in range(4): pal.paste(frames[int(i*(len(frames)-1)/3)],(0,frames[0].height*i))
            pal=pal.quantize(colors=colors,method=Image.MEDIANCUT)
            out=[f.quantize(palette=pal,dither=Image.NONE) for f in frames]
            durations=[50*step]*len(out)
            if a=='death': durations[-1]=1200
            buf=io.BytesIO(); out[0].save(buf,'GIF',save_all=True,append_images=out[1:],duration=durations,loop=0,optimize=True)
            cards.append('<figure><img alt="%s" src="data:image/gif;base64,%s"><figcaption>%s</figcaption></figure>'%(title,base64.b64encode(buf.getvalue()).decode(),title))
        html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>
<style>body{margin:0;padding:12px;background:var(--background,#fff);color:var(--foreground,#171717);font-family:var(--font-sans,system-ui)}
h2{margin:0 0 10px;font-size:15px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}
figure{margin:0;border:1px solid var(--border,#ddd);border-radius:var(--radius,8px);overflow:hidden;background:var(--card,#fff)}
img{display:block;width:100%%;image-rendering:pixelated;background:#1a0e26}figcaption{padding:6px 8px;font-size:13px;color:var(--card-foreground,#171717)}</style>
<h2>%s</h2><div class="grid">%s</div>'''%(name,name,''.join(cards))
        if len(html.encode())<505000: break
    open(os.path.join(scratch,'char3d-%s-9d1c.html'%who),'w').write(html)
    print(who,colors,step,scale,len(html.encode())//1024,'KB')
