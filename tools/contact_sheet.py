import json,glob,os,sys
from PIL import Image,ImageDraw
root=sys.argv[1]; out=sys.argv[2]; pat=sys.argv[3]; Z=int(sys.argv[4]); cols=int(sys.argv[5])
man=json.load(open(root+'/assets/hd/manifest.json'))
cells=[]
for f in sorted(glob.glob(root+'/assets/hd/sprites/'+pat)):
    key='sprites/'+os.path.basename(f)
    m=man.get(key,{})
    im=Image.open(f).convert('RGBA'); h=m.get('h',8); v=m.get('v',4)
    fw=im.width//h; fh=im.height//v
    fr=im.crop((0,0,fw,fh)); bb=fr.getbbox()
    if bb: fr=fr.crop(bb)
    cells.append((os.path.basename(f)[:-8],fr))
CW=max(c[1].width for c in cells)*Z+6; CH=max(c[1].height for c in cells)*Z+18
rows=(len(cells)+cols-1)//cols
sh=Image.new('RGB',(cols*CW,rows*CH),(40,40,60)); d=ImageDraw.Draw(sh)
for i,(n,im) in enumerate(cells):
    x=(i%cols)*CW;y=(i//cols)*CH
    r=im.resize((im.width*Z,im.height*Z),Image.NEAREST)
    sh.paste(r,(x+3,y+16),r); d.text((x+2,y+2),n,fill=(255,255,0))
sh.save(out)
