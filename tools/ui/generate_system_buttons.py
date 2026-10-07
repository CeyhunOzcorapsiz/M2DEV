"""Modern text buttons with the exact public atlas crop sizes (no hitbox changes)."""
import json
from pathlib import Path
import re
from generate_modern_buttons import ROOT, OUTPUT, texture, rgb

STYLES = ('small','middle','large','big','xlarge','small_thin','xlarge_thin','xsmall')
def dimensions(path):
    data=path.read_text(encoding='utf-8')
    rect={key:int(re.search(r'(?m)^'+key+r'\s+(\d+)',data)[1]) for key in ('left','top','right','bottom')}
    return rect['right']-rect['left'],rect['bottom']-rect['top']

def main():
    tokens=json.loads((ROOT/'docs/design/modern-ui-tokens.json').read_text(encoding='utf-8'))
    public=ROOT/'m2dev-client/assets/ETC/ymir work/ui/public'
    manifest={}; sizes=set()
    for style in STYLES:
        size=dimensions(public/(style+'_button_01.sub'))
        sizes.add(size)
        for index,state in enumerate(('default','hover','pressed'),1):
            name=style+'_button_0%d.sub'%index
            assert dimensions(public/name)==size, name
            manifest[name]=(size[0],size[1],state)
    for width,height in sizes:
        for role,states in tokens['buttons'].items():
            for state,colors in states.items():
                name='system_%dx%d_%s_%s.tga'%(width,height,role,state)
                (OUTPUT/name).write_bytes(texture(width,height,min(4,height//3),rgb(colors['fill']),rgb(colors['border'])))
    target=ROOT/'m2dev-client/assets/root/uimodernsystemdata.py'
    target.write_text('"""Generated atlas mapping; regenerate with generate_system_buttons.py."""\nBUTTON_IMAGES = '+repr(manifest)+'\n',encoding='utf-8')
    (ROOT/'docs/design/system-button-sizes.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    from PIL import Image, ImageDraw, ImageFont
    sheet=Image.new('RGBA',(900,56+len(sizes)*48),(16,20,28,255))
    draw=ImageDraw.Draw(sheet); font=ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf',12)
    draw.text((12,10),'UI05 — native buton dokuları / eski atlas ölçüleri',font=font,fill='#F2EDE3')
    for row,(width,height) in enumerate(sorted(sizes)):
        y=56+row*48
        draw.text((12,y),'%d × %d'%(width,height),font=font,fill='#F2EDE3')
        for column,state in enumerate(('default','hover','pressed','disabled')):
            image=Image.open(OUTPUT/('system_%dx%d_secondary_%s.tga'%(width,height,state))).convert('RGBA')
            sheet.alpha_composite(image,(100+column*200,y))
            if row==0:
                draw.text((100+column*200,32),state,font=font,fill='#F2EDE3')
    preview=ROOT/'docs/design/previews/system-buttons-ui05.png'
    sheet.convert('RGB').save(preview)
    print('Generated %d size-preserving native system button textures.'%(len(sizes)*12))
if __name__=='__main__': main()
