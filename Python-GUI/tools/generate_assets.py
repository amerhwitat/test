"""Prepare the stored Chimera application icon and four generic avatars."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=Path(__file__).resolve().parents[1];A=ROOT/"assets"
def font(n):
 for name in ("DejaVuSans-Bold.ttf","arial.ttf","LiberationSans-Bold.ttf"):
  try:return ImageFont.truetype(name,n)
  except OSError:pass
 return ImageFont.load_default()
def main():
 icons=A/"icons";avatars=A/"avatars";icons.mkdir(parents=True,exist_ok=True);avatars.mkdir(parents=True,exist_ok=True)
 # app.png is the stored project icon. Keep it intact and derive platform icon
 # formats from that artwork so the EXE, title bar and taskbar stay consistent.
 source=icons/"app.png"
 if source.is_file():
  with Image.open(source) as original:
   im=ImageOps.fit(original.convert("RGBA"),(256,256),method=Image.Resampling.LANCZOS)
 else:
  im=Image.new("RGBA",(256,256),(16,24,40,255));d=ImageDraw.Draw(im)
  d.rounded_rectangle((12,12,244,244),radius=48,fill=(20,39,64,255),outline=(58,190,180,255),width=8)
  d.polygon([(128,34),(202,76),(202,164),(128,218),(54,164),(54,76)],fill=(27,74,105,255),outline=(102,220,206,255))
  nodes=[(128,77),(91,112),(165,112),(104,166),(152,166),(128,190)]
  for a,b in [(0,1),(0,2),(1,3),(2,4),(3,5),(4,5),(1,2),(3,4)]:d.line((nodes[a],nodes[b]),fill=(150,239,225,255),width=6)
  for x,y in nodes:d.ellipse((x-10,y-10,x+10,y+10),fill=(245,250,255,255),outline=(58,190,180,255),width=4)
 im.save(icons/"chimera.png")
 im.save(icons/"chimera.ico",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
 im.save(icons/"chimera.icns")
 for name,letter,bg,fg in [("researcher","R",(37,99,145),(211,237,244)),("crypto","C",(108,77,153),(239,226,255)),("neural","N",(33,126,111),(220,250,237)),("systems","S",(157,92,54),(255,235,216))]:
  im=Image.new("RGBA",(160,160),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((5,5,155,155),fill=bg+(255,),outline=(238,247,255,255),width=5);d.ellipse((48,29,112,93),fill=fg+(255,));d.rounded_rectangle((31,88,129,145),radius=35,fill=fg+(255,));d.ellipse((58,47,70,59),fill=bg+(255,));d.ellipse((90,47,102,59),fill=bg+(255,));d.arc((66,58,94,80),0,180,fill=bg+(255,),width=4);d.text((80,124),letter,font=font(23),fill=bg+(255,),anchor="mm");im.save(avatars/f"avatar-{name}.png")
if __name__=="__main__":main()
