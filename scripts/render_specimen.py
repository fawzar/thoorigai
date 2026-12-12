"""Render actual installed-style glyphs via Pillow's HarfBuzz/RAQM engine."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import unicodedata, csv
ROOT=Path(__file__).resolve().parents[1]
FONT=ROOT/'fonts/ttf/FawzarBrush-Bold.ttf'
def font(size):return ImageFont.truetype(FONT,size,layout_engine=ImageFont.Layout.RAQM)
def main():
    bg='#151619';white='#fbf7ee';orange='#ff9634'
    im=Image.new('RGB',(1600,1120),bg);d=ImageDraw.Draw(im)
    labels=[p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/System/Library/Fonts/Supplemental/Arial.ttf','C:/Windows/Fonts/arial.ttf') if Path(p).exists()]
    tiny=ImageFont.truetype(labels[0],22) if labels else ImageFont.load_default(22)
    d.text((54,30),'FAWZAR BRUSH  /  01',font=tiny,fill=orange)
    d.line((55,70,1545,70),fill='#555456',width=2)
    d.text((48,90),'தமிழ் எழுத்துரு',font=font(152),fill=white,language='ta')
    d.text((60,312),'முயற்சி வெற்றி',font=font(112),fill=orange,language='ta')
    d.line((55,498,1545,498),fill='#555456',width=2)
    groups=[('VOWELS + AYTHAM','அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ ஃ',57),('CONSONANTS','க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன',43),('VOWEL FORMS','க கா கி கீ கு கூ கெ கே கை கொ கோ கௌ க்',55),('LATIN + NUMERALS','FAWZAR BRUSH 0123456789  •  ௦௧௨௩௪௫௬௭௮௯',52)]
    for i,(label,s,sz) in enumerate(groups):
        y=518+133*i;d.text((55,y),label,font=tiny,fill=orange)
        d.text((54,y+29),s,font=font(sz),fill=white,language='ta')
    d.text((55,1080),'UNICODE TAMIL + LATIN  •  BOLD 700  •  VERSION 1.000  •  OFL 1.1',font=tiny,fill='#bab8b5')
    im.save(ROOT/'documentation/specimen.png')
    cons='கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ'; signs=['','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ','்']
    chart=Image.new('RGB',(2210,2650),'#fbf7ee');d=ImageDraw.Draw(chart)
    d.text((35,20),'FAWZAR BRUSH  /  TAMIL CONSONANT × VOWEL-SIGN CHART',font=tiny,fill='#313238')
    labels=['a','aa','i','ii','u','uu','e','ee','ai','o','oo','au','mei']
    x0=20; y0=100; cw=166; ch=106
    for j,l in enumerate(labels): d.text((x0+j*cw+50,63),l,font=tiny,fill='#915000')
    for i,c in enumerate(cons):
        for j,s in enumerate(signs):
            x=x0+j*cw;y=y0+i*ch
            d.rectangle((x,y,x+cw,y+ch),outline='#d8d1c8',fill='#fffdf8' if i%2==0 else '#f5f1e9')
            sz=57; f=font(sz); st=c+s; bounds=f.getbbox(st,language='ta')
            while bounds[2]-bounds[0]>cw-15:
                sz-=2;f=font(sz);bounds=f.getbbox(st,language='ta')
            d.text((x+cw/2-(bounds[0]+bounds[2])/2,y+ch/2-(bounds[1]+bounds[3])/2),st,font=f,fill='#151619',language='ta')
    chart.save(ROOT/'documentation/tamil-glyph-chart.png')
    tt=TTFont(FONT)
    with (ROOT/'documentation/unicode-coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Codepoint','Character','Unicode Name','Glyph Name'])
        for cp,g in sorted(tt.getBestCmap().items()):
            c=chr(cp);w.writerow([f'U+{cp:04X}',c if unicodedata.category(c)[0] not in 'CM' else '',unicodedata.name(c,'(control or unassigned name)'),g])
if __name__=='__main__':main()
