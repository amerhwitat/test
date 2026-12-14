"""Generate the Chimera app icon, button icon family, and profile avatars."""
from pathlib import Path
from io import BytesIO
import base64
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=Path(__file__).resolve().parents[1];A=ROOT/"assets"
def font(n):
 for name in ("DejaVuSans-Bold.ttf","arial.ttf","LiberationSans-Bold.ttf"):
  try:return ImageFont.truetype(name,n)
  except OSError:pass
 return ImageFont.load_default()
def _draw_icon(name,path):
 im=Image.new("RGBA",(64,64),(0,0,0,0));d=ImageDraw.Draw(im)
 d.ellipse((3,3,61,61),fill=(20,39,64,255),outline=(74,202,190,255),width=3)
 white=(238,248,255,255);teal=(96,224,207,255);gold=(255,197,92,255)
 if name=="brain":
  for b in [(15,19,32,38),(25,10,42,29),(34,17,51,36),(14,31,32,49),(32,32,50,49)]:d.ellipse(b,outline=white,width=3)
  d.line((31,14,31,49),fill=gold,width=2);d.line((19,27,43,27),fill=teal,width=2)
  for p in [(20,24),(42,23),(22,41),(41,41),(31,15)]:d.ellipse((p[0]-2,p[1]-2,p[0]+2,p[1]+2),fill=gold)
 elif name=="wallet":
  d.rounded_rectangle((12,17,52,48),radius=6,outline=white,width=3);d.rounded_rectangle((34,25,54,41),radius=4,fill=(36,83,111,255),outline=teal,width=2);d.ellipse((39,30,44,35),fill=gold)
 elif name=="database":
  d.ellipse((14,13,50,25),outline=white,width=3);d.arc((14,18,50,35),0,180,fill=teal,width=3);d.arc((14,28,50,45),0,180,fill=teal,width=3);d.line((14,19,14,40),fill=white,width=3);d.line((50,19,50,40),fill=white,width=3);d.arc((14,34,50,51),0,180,fill=white,width=3)
 elif name=="search":
  d.ellipse((13,12,39,38),outline=white,width=4);d.line((34,34,52,52),fill=gold,width=5)
 elif name=="save":
  d.rounded_rectangle((13,11,51,53),radius=4,outline=white,width=3);d.rectangle((21,12,43,27),fill=teal);d.rectangle((22,35,42,49),outline=white,width=2);d.line((25,39,39,39),fill=gold,width=2)
 elif name=="send":
  d.line((12,32,51,13),fill=white,width=4);d.line((12,32,51,51),fill=white,width=4);d.line((12,32,51,32),fill=teal,width=3);d.polygon([(51,13),(44,36),(34,27)],fill=gold)
 elif name=="folder":
  d.rounded_rectangle((11,20,53,49),radius=4,outline=white,width=3);d.polygon([(12,20),(25,20),(30,26),(52,26),(52,49),(12,49)],outline=teal,fill=(35,78,104,255))
 elif name=="network":
  pts=[(31,14),(15,40),(47,40),(31,51)]
  for a,b in [(0,1),(0,2),(1,2),(1,3),(2,3),(0,3)]:d.line((pts[a][0],pts[a][1],pts[b][0],pts[b][1]),fill=teal,width=2)
  for x,y in pts:d.ellipse((x-5,y-5,x+5,y+5),fill=gold,outline=white,width=2)
 elif name=="chart":
  d.line((13,50,13,14),fill=white,width=3);d.line((13,50,53,50),fill=white,width=3);d.line((18,42,28,32,37,37,49,19),fill=teal,width=4);d.polygon([(49,19),(40,21),(47,28)],fill=gold)
 elif name=="refresh":
  d.arc((13,13,51,51),35,300,fill=white,width=4);d.polygon([(47,12),(51,27),(37,22)],fill=gold)
 elif name=="address":
  d.ellipse((17,10,47,40),outline=white,width=3);d.ellipse((27,20,37,30),fill=gold);d.polygon([(18,32),(46,32),(32,55)],fill=teal)
 elif name=="settings":
  d.ellipse((20,20,44,44),outline=white,width=4);d.ellipse((27,27,37,37),fill=gold)
  import math
  for a in range(0,360,45):
   import math as _m
   x1=32+17*_m.cos(_m.radians(a));y1=32+17*_m.sin(_m.radians(a));x2=32+24*_m.cos(_m.radians(a));y2=32+24*_m.sin(_m.radians(a));d.line((x1,y1,x2,y2),fill=teal,width=4)
 im.save(path)
def main():
 icons=A/"icons";avatars=A/"avatars";icons.mkdir(parents=True,exist_ok=True);avatars.mkdir(parents=True,exist_ok=True)
 source=icons/"app.png"
 if source.is_file():
  with Image.open(source) as original: im=ImageOps.fit(original.convert("RGBA"),(256,256),method=Image.Resampling.LANCZOS)
 else:
  im=Image.new("RGBA",(256,256),(16,24,40,255));d=ImageDraw.Draw(im);d.rounded_rectangle((12,12,244,244),radius=48,fill=(20,39,64,255),outline=(58,190,180,255),width=8);d.polygon([(128,34),(202,76),(202,164),(128,218),(54,164),(54,76)],fill=(27,74,105,255),outline=(102,220,206,255),width=5)
  nodes=[(128,77),(91,112),(165,112),(104,166),(152,166),(128,190)]
  for a,b in [(0,1),(0,2),(1,3),(2,4),(3,5),(4,5),(1,2),(3,4)]:d.line((nodes[a],nodes[b]),fill=(150,239,225,255),width=6)
  for x,y in nodes:d.ellipse((x-10,y-10,x+10,y+10),fill=(245,250,255,255),outline=(58,190,180,255),width=4)
 im.save(icons/"chimera.png");im.save(icons/"chimera.ico",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]);im.save(icons/"chimera.icns")
 for name in ("brain","wallet","database","search","save","send","folder","network","chart","refresh","address","settings"):_draw_icon(name,icons/(name+".png"))
 # Restore individual, purpose-matched icons from the user's Library icon sheet.
 atlas_file=icons/"library_icon_atlas.b64"
 if atlas_file.is_file():
  atlas=Image.open(BytesIO(base64.b64decode(atlas_file.read_text(encoding="ascii").strip()))).convert("RGBA")
  tile_w,tile_h=atlas.width//4,atlas.height//2
  for index,name in enumerate(("terminal","folder","browser","settings","security","network","monitor")):
   x=(index%4)*tile_w;y=(index//4)*tile_h
   tile=atlas.crop((x,y,x+tile_w,y+tile_h)).resize((64,64),Image.Resampling.LANCZOS)
   tile.save(icons/("library-"+name+".png"))
 for name,letter,bg,fg in [("researcher","R",(37,99,145),(211,237,244)),("crypto","C",(108,77,153),(239,226,255)),("neural","N",(33,126,111),(220,250,237)),("systems","S",(157,92,54),(255,235,216))]:
  avatar=Image.new("RGBA",(160,160),(0,0,0,0));d=ImageDraw.Draw(avatar);d.ellipse((5,5,155,155),fill=bg+(255,),outline=(238,247,255,255),width=5);d.ellipse((48,29,112,93),fill=fg+(255,));d.rounded_rectangle((31,88,129,145),radius=35,fill=fg+(255,));d.ellipse((58,47,70,59),fill=bg+(255,));d.ellipse((90,47,102,59),fill=bg+(255,));d.arc((66,58,94,80),0,180,fill=bg+(255,),width=4);d.text((80,124),letter,font=font(23),fill=bg+(255,),anchor="mm");avatar.save(avatars/f"avatar-{name}.png")
if __name__=="__main__":main()
