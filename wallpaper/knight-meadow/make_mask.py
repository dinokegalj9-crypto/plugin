import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src=Image.open(__import__('sys').argv[1]).convert('RGB')
W,H=src.size
hsv=np.asarray(src.convert('HSV')).astype(np.float32)/255.
h,s,v=hsv[...,0]*360,hsv[...,1],hsv[...,2]
# vegetation: green/yellow hues with saturation, plus bright flowers (any saturated colour) in the meadow
veg=((h>35)&(h<170)&(s>0.25)).astype(np.float32)
flowers=(((s>0.35)&(v>0.45))|((s<0.2)&(v>0.75))).astype(np.float32)
ys=np.arange(H)[:,None]/H; xs=np.arange(W)[None,:]/W
def poly(pts,blur):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(pts,fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255.
knight=poly([(1185,200),(1200,176),(1236,173),(1258,195),(1265,216),(1292,224),(1294,142),(1320,142),(1313,226),(1337,250),(1348,282),(1358,322),(1378,368),(1384,402),(1362,424),(1302,428),(1266,444),(1240,450),(1150,450),(1100,456),(995,458),(995,432),(1058,408),(1104,393),(1138,362),(1148,328),(1158,290),(1183,262),(1190,234)],6)
knight=np.clip(knight*1.6,0,1)
sky=poly([(372,0),(700,0),(700,215),(650,232),(560,232),(470,225),(372,240)],14)  # sky window, castle, distant hills
castle_hills=poly([(372,180),(700,180),(700,300),(372,300)],10)
trunkL=poly([(40,60),(150,60),(175,340),(70,350)],8)
trunkR=poly([(1660,0),(1760,0),(1775,220),(1680,220)],8)
castle=poly([(520,140),(680,140),(700,300),(372,300),(372,215)],10)
still=np.clip(knight+castle*1.0+trunkL*0.6+trunkR*0.6,0,1)
# meadow band (bottom) vs foliage band (top) with a soft transition that follows the terrain
meadow_top=np.where(xs<0.36,0.56,np.where(xs<0.55,0.62,0.50))
meadow_top=np.asarray(Image.fromarray((meadow_top*255).astype(np.uint8).repeat(H,0)).filter(ImageFilter.GaussianBlur(40)))/255.
meadow=1/(1+np.exp(-(ys-meadow_top)*40))
vegsoft=np.asarray(Image.fromarray((np.maximum(veg,flowers*meadow)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)))/255.
grass=(0.75+0.25*vegsoft)*meadow*(1-still)
grass*=np.clip((ys-meadow_top+0.15)*3,0.35,1.0)   # stronger toward the viewer
leaves=(0.45+0.55*np.asarray(Image.fromarray((veg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)))/255.)*(1-meadow)*(1-still)
leaves*=np.clip(1.5-ys*1.3,0.35,1)   # canopy at top moves most
fog=poly([(250,250),(720,240),(760,330),(560,360),(260,330)],30)
rays=np.zeros_like(fog)
out=np.stack([grass,leaves,fog,1-knight],-1)
img=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA').resize((1920,540),Image.LANCZOS)
img.save(__import__('sys').argv[2])
