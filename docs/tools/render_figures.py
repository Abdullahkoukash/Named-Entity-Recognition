"""Rebuild the README graphics: python -m pip install Pillow; python docs/tools/render_figures.py"""
import json
from collections import Counter
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs'
records = json.loads(next(ROOT.glob('project-*.json')).read_text())
counts = Counter(x['value']['labels'][0] for r in records for x in r['annotations'][0]['result'])
sample = next(r for r in records if 'striker Robert Lewandowski who plays for FC Barcelona' in r['data']['text'])
marks = sorted((x['value'] for x in sample['annotations'][0]['result']), key=lambda v: v['start'])
assert [(x['text'], x['labels'][0]) for x in marks] == [('Robert Lewandowski','SpName'),('FC Barcelona','Verein')]
paper, ink, green, coral = '#faf4e5','#142e29','#b7ed76','#ffab85'
@lru_cache(None)
def font(size,kind='normal'):
    fonts={'normal':['DejaVuSans.ttf','/System/Library/Fonts/HelveticaNeue.ttc'],
           'bold':['DejaVuSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'],
           'mono':['DejaVuSansMono.ttf','/System/Library/Fonts/Menlo.ttc']}
    for f in fonts[kind]:
        try:return ImageFont.truetype(f,size)
        except OSError:pass
    raise RuntimeError('Install DejaVu Sans and DejaVu Sans Mono.')
def label(d,xy,s,n,col=ink,kind='normal',anchor='lt'):
    d.text(xy,s,font=font(n,kind),fill=col,anchor=anchor)
def field(d):
    # Decorative pitch marking, separate from the annotation.
    c='#446057';d.rectangle((810,60,1060,197),outline=c,width=2)
    d.line((935,60,935,197),fill=c,width=2);d.ellipse((907,100,963,156),outline=c,width=2)
    for x,x2 in [(810,840),(1030,1060)]: d.rectangle((x,98,x2,158),outline=c,width=2)
def hero(progress):
    im=Image.new('RGB',(1100,534),ink);d=ImageDraw.Draw(im);field(d)
    label(d,(38,28),'TOUCHLINE   /   LANGUAGE LAB',17,green,'mono')
    label(d,(38,88),'Spot the player. Spot the club.',51,paper,'bold')
    label(d,(40,157),'How a football tweet becomes a sequence of labels',23,'#d4dfd1')
    d.rectangle((0,222,1100,534),fill=paper)
    label(d,(39,247),'01   /   ANNOTATED TWEET EXCERPT',16,ink,'mono')
    label(d,(1060,247),'BIO TOKEN LABELS',16,ink,'mono','rt')
    d.line((39,279,1060,279),fill='#c1c6b7',width=2)
    tokens=[('Robert','B-SpName',green),('Lewandowski','I-SpName',green),('who','O',None),('plays','O',None),('for','O',None),('FC','B-Verein',coral),('Barcelona','I-Verein',coral)]
    x=39
    for i,(word,tag,color) in enumerate(tokens):
        ft=font(31,'bold' if color else 'normal');w=max(d.textlength(word,font=ft), d.textlength(tag,font=font(16,'mono')))+14
        strength=max(0,min(1,progress-i))
        if color and strength:
            d.rectangle((x,307,x+w*strength,355),fill=color)
        label(d,(x+6,316),word,31,ink,'bold' if color else 'normal')
        if strength>0.48:
            label(d,(x+6,372),tag,16,'#3c534a','mono')
        x+=w+4
    assert x<1070
    d.line((39,417,1060,417),fill='#c1c6b7',width=2)
    for x,c,t in [(39,green,'Player'),(199,coral,'Club')]:
        d.rectangle((x,451,x+18,469),fill=c,outline=ink);label(d,(x+29,451),t,21)
    label(d,(400,451),'B  begins a name     I  continues it     O  outside',18,ink,'mono')
    return im

frames=[hero(j/3) for j in range(22)]
frames[-1].save(DOC/'annotated-tweet.png')
frames[0].save(DOC/'annotated-tweet.gif',save_all=True,append_images=frames[1:],duration=[650]+[125]*20+[3100],loop=0,optimize=True)
names={'Verein':'Club','SpName':'Player','TrName':'Coach','Stadion':'Stadium','Date':'Date','geo. Ort':'Location','Nation':'Nation','Time':'Time'}
im=Image.new('RGB',(1100,670),paper);d=ImageDraw.Draw(im); total=sum(counts.values())
d.rectangle((0,0,1100,161),fill=ink)
label(d,(38,24),'TOUCHLINE   /   CORPUS STATISTICS',17,green,'mono')
label(d,(38,70),'Who gets mentioned?',49,paper,'bold')
label(d,(1056,69),str(total),46,green,'bold','rt');label(d,(1056,125),'ANNOTATED SPANS',15,paper,'mono','rt')
label(d,(39,191),f'{len(records)} posts   /   8 entity types',19,ink,'mono')
label(d,(1055,193),'One full block = 10 spans',18,ink,'mono','rt')
for i,(k,n) in enumerate(counts.most_common()):
    y=247+i*45
    label(d,(39,y),f'{i+1:02}',16,'#586b60','mono')
    label(d,(90,y-4),names[k],23,ink,'bold')
    for j in range(27):
        x=252+j*25
        d.rectangle((x,y,x+20,y+15),fill='#e4e6d9')
        a=min(10,max(0,n-j*10))
        if a:d.rectangle((x,y,x+2*a-1,y+15),fill={'Verein':'#b95d38','SpName':'#487634'}.get(k,'#52695e'))
    label(d,(1055,y-3),str(n),23,ink,'mono','rt')
d.line((38,614,1056,614),fill='#c1c6b7',width=2)
label(d,(39,634),f"Players and clubs account for {sum(counts[k] for k in ('Verein','SpName'))} of {total} mentions.",22,ink)
im.save(DOC/'entity-counts.png',optimize=True)
