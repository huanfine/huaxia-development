"""TEST_ONLY renderer. pip install pillow shapely pyproj
Uses bundled modern Natural Earth-derived outline, not ancient geographic claims.
"""
from pathlib import Path
import json,random
from shapely.geometry import shape, box
from pyproj import Transformer
from PIL import Image,ImageDraw
D=Path(__file__).parent
land=shape(json.loads((D/'land_outline_MODERN_TEST_ONLY.geojson').read_text())['features'][0]['geometry'])
proj=Transformer.from_crs('EPSG:4326','EPSG:3857',always_xy=True)

def render(view):
 W,H=view['canvas']; x1,y1,x2,y2=view['bboxWgs84']
 ax,ay=proj.transform(x1,y1); bx,by=proj.transform(x2,y2)
 scale=min((W-32)/(bx-ax),(H-32)/(by-ay))
 dx=(W-(bx-ax)*scale)/2; dy=(H-(by-ay)*scale)/2
 def pix(lon,lat):
  x,y=proj.transform(lon,lat);return (dx+(x-ax)*scale,H-dy-(y-ay)*scale)
 im=Image.new('RGB',(W,H),(150,166,159));draw=ImageDraw.Draw(im)
 def polygons(geometry):
  if geometry.is_empty:return
  if geometry.geom_type=='Polygon':yield geometry
  elif hasattr(geometry,'geoms'):
   for g in geometry.geoms:yield from polygons(g)
 for p in polygons(land.intersection(box(x1,y1,x2,y2))):
  pts=[pix(*xy[:2]) for xy in p.exterior.coords]
  draw.polygon(pts,fill=(211,196,156));draw.line(pts,fill=(83,92,77),width=max(2,W//550))
  for hole in p.interiors:draw.polygon([pix(*xy[:2]) for xy in hole.coords],fill=(150,166,159))
 im.save(D/view['filename'])
if __name__=='__main__':
 for v in json.loads((D/'viewports.json').read_text())['views']:render(v)
 print('Rendered TEST_ONLY reference views')
