#!/usr/bin/env python3
"""Rebuild Fawzar Brush from the bundled OFL Noto foundations."""
from pathlib import Path
import math, hashlib, copy
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, Glyph
from fontTools.ttLib.tables import ttProgram
from fontTools.misc.roundTools import otRound
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'sources/upstream'
FAMILY='Fawzar Brush'
PS='FawzarBrush-Bold'
COPYRIGHT='Copyright 2017 Google Inc. All Rights Reserved. Copyright 2015 Google LLC. All Rights Reserved. Modified 2026 by the Fawzar Brush Project Authors.'
# Define a display family with a built-in forward lean; it has no separate upright face.
SX=.91
SHEAR=.30
Y_SCALE=1.0
def form(x,y):
    # A continuous, reversible base deformation: compact width, forward tilt,
    # and a slight calligraphic bow. A subtle rising brush baseline is intentional.
    return (SX*x+SHEAR*y+22*math.sin(y/190),Y_SCALE*y+0.045*x+11*math.sin(x/145)*math.sin(y/200))

def source_merge():
    tamil=TTFont(BASE/'NotoSansTamil-Bold.ttf')
    latin=TTFont(BASE/'NotoSans-Bold.ttf')
    chars=set(tamil.getBestCmap())
    # 0x250-0x2FF, 0x2C60-0x2C7F and 0xA720-0xA7FF add the lowercase partners of
    # Latin Extended-B capitals (ɓ ɗ ɛ ɔ ə...) and spacing accents (ˆ ˇ ˘ ˙ ˚ ˛ ˜).
    ranges=[(0x20,0x24F),(0x250,0x2FF),(0x300,0x36F),(0x2C60,0x2C7F),(0xA720,0xA7FF),(0x1E00,0x1EFF),(0x2000,0x206F),(0x20A0,0x20CF),(0x2100,0x214F),(0x2190,0x21FF),(0x2200,0x22FF)]
    add={c for c in latin.getBestCmap() if c not in chars and any(a<=c<=b for a,b in ranges)}
    opt=subset.Options()
    opt.layout_features=['*']
    opt.hinting=False
    sub=subset.Subsetter(options=opt)
    sub.populate(unicodes=add); sub.subset(latin)
    with TemporaryDirectory() as tmp:
        tamil_path=str(Path(tmp)/'tamil.ttf'); latin_path=str(Path(tmp)/'latin.ttf')
        for f in (tamil,latin):
            for tag in ('DSIG','fpgm','prep','cvt '):
                if tag in f: del f[tag]
            for glyph in f['glyf'].glyphs.values():
                if hasattr(glyph,'program'):
                    glyph.program=ttProgram.Program(); glyph.program.fromBytecode([])
        tamil.save(tamil_path); latin.save(latin_path)
        merged=Merger().merge([tamil_path,latin_path])
    attach_dotted_circle(merged)
    return merged

def attach_dotted_circle(font):
    # Give the dotted circle (U+25CC) base anchors in every mark lookup that lacks
    # them, so a combining mark typed on its own is drawn over the circle.
    import copy
    dc=font.getBestCmap().get(0x25CC)
    if not dc or 'GPOS' not in font: return
    hmtx=font['hmtx']
    for lookup in font['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType!=4: continue
        for st in lookup.SubTable:
            bases=st.BaseCoverage.glyphs
            if dc in bases: continue
            ref=next((g for g in ('o','katamil','ka-tamil','uni0B95') if g in bases),bases[0])
            rec=copy.deepcopy(st.BaseArray.BaseRecord[bases.index(ref)])
            dx=(hmtx[dc][0]-hmtx[ref][0])//2
            for a in rec.BaseAnchor:
                if a is None: continue
                a.XCoordinate+=dx
                if getattr(a,'Format',1)==2: a.Format=1; del a.AnchorPoint
            pairs=sorted(zip(bases+[dc],st.BaseArray.BaseRecord+[rec]),key=lambda p:font.getGlyphID(p[0]))
            st.BaseCoverage.glyphs=[p[0] for p in pairs]
            st.BaseArray.BaseRecord=[p[1] for p in pairs]; st.BaseArray.BaseCount=len(pairs)

def shape_glyphs(font):
    glyf=font['glyf']
    original={}
    for name in font.getGlyphOrder():
        glyph=glyf[name]
        coords, ends, flags=glyph.getCoordinates(glyf)
        original[name]=(list(coords),list(ends),list(flags))
    for name,(coords,ends,flags) in original.items():
        if not coords: continue
        new=[]
        start=0
        for contour_index,end in enumerate(ends):
            pts=coords[start:end+1]
            count=len(pts)
            # Smooth orientation-sensitive pressure: expand outside edges on
            # vertical and diagonal strokes, keep cross strokes a little leaner.
            # Distinct contour phases make the stroke boundaries less mechanical.
            for i,(x,y) in enumerate(pts):
                prev=pts[(i-1)%count]; nxt=pts[(i+1)%count]
                tx,ty=nxt[0]-prev[0],nxt[1]-prev[1]
                length=math.hypot(tx,ty) or 1
                nx,ny=-ty/length,tx/length
                angle=math.atan2(ty,tx)
                pressure=2+18*abs(nx)+14.0*math.sin(2*angle+.95)
                # Low-frequency nib modulation, not pixel noise.
                pressure+=8.0*math.sin(x/105+y/115+contour_index*.7)
                # Narrow counters in composed Tamil letters must remain open.
                if "uvowelsign" in name: pressure*=.24
                elif "tamil" in name.lower(): pressure*=.65
                # Avoid displacing tight contour joints by more than the adjacent span.
                local=min(math.hypot(x-prev[0],y-prev[1]),math.hypot(nxt[0]-x,nxt[1]-y))
                pressure=max(-local*.27,min(local*.27,pressure))
                # Do not over-expand narrow diacritics or combining marks.
                if name in ('viramatamil','anusvaratamil') or 'uni03' in name or 'comb' in name.lower():
                    pressure*=.38
                x2,y2=form(x+pressure*nx,y+pressure*ny)
                # Subtle directional lift near upper/deep strokes, keeping
                # bounds and marks stable. The effect is independent of glyph order.
                x2+=14*math.sin(x/127+y/182)*math.sin(y/220)
                y2+=9*math.sin(x/125+y/140)*math.sin(y/260)
                new.append((otRound(x2),otRound(y2)))
            start=end+1
        g=Glyph(); g.numberOfContours=len(ends)
        g.coordinates=GlyphCoordinates(new);g.endPtsOfContours=ends
        # Only ON_CURVE bit is necessary; source compression flags and hints are not.
        from array import array
        g.flags=array('B',[v&1 for v in flags])
        g.program=ttProgram.Program();g.program.fromBytecode([])
        glyf[name]=g
    for name in font.getGlyphOrder():
        g=glyf[name]; g.recalcBounds(glyf)
        adv,lsb=font['hmtx'].metrics[name]
        font['hmtx'].metrics[name]=(max(0,otRound(adv*SX+(19 if adv>100 else 0))), getattr(g,'xMin',0) if g.numberOfContours else otRound(lsb*SX))

def transform_layout(font):
    # Transform all mark/base/cursive anchors and horizontal kerning with the
    # same coordinate map as the glyphs. Keep all Indic substitution features.
    seen=set()
    def walk(obj):
        if obj is None or isinstance(obj,(str,int,float,bytes,bool)):return
        if id(obj) in seen:return
        seen.add(id(obj))
        if isinstance(obj,(list,tuple)):
            for o in obj:walk(o)
        elif isinstance(obj,dict):
            for o in obj.values():walk(o)
        elif hasattr(obj,'__dict__'):
            if hasattr(obj,'XCoordinate') and hasattr(obj,'YCoordinate'):
                obj.XCoordinate,obj.YCoordinate=map(otRound,form(obj.XCoordinate,obj.YCoordinate))
                if hasattr(obj,'AnchorPoint'):
                    # We flattened the composites; explicit coordinates are reliable.
                    obj.Format=1
                    del obj.AnchorPoint
            if hasattr(obj,'XAdvance') and obj.XAdvance is not None: obj.XAdvance=otRound(obj.XAdvance*SX)
            if hasattr(obj,'XPlacement') and obj.XPlacement is not None:
                obj.XPlacement=otRound(SX*obj.XPlacement+SHEAR*(getattr(obj,'YPlacement',0) or 0))
            for o in vars(obj).values():walk(o)
    if 'GPOS' in font: walk(font['GPOS'].table)
    if 'GDEF' in font: walk(font['GDEF'].table)

def name_font(font):
    name=font['name']
    # Discard stale upstream family-specific IDs but preserve origin in the notice.
    name.names=[]
    values={0:COPYRIGHT,1:FAMILY,2:'Bold',3:'FawzarBrush-Bold;1.000;2026',
        4:FAMILY+' Bold',5:'Version 1.000',6:PS,8:'Fawzar Brush Project',
        9:'Fawzar Brush Project; Noto source designers: Jelle Bosma and Monotype Design Team',
        10:'A bold forward-leaning Tamil display design based on OFL-licensed Noto outlines, with transformed brush-inspired pressure and contours.',
        13:'Licensed under the SIL Open Font License, Version 1.1.',14:'https://openfontlicense.org/open-font-license-official-text/',
        }
    for nid,value in values.items():
        name.setName(value,nid,3,1,0x409)
        name.setName(value,nid,1,0,0)
    font['head'].fontRevision=1
    font['head'].macStyle=1
    os2=font['OS/2']
    os2.usWeightClass=700
    os2.usWidthClass=5
    os2.fsSelection=(os2.fsSelection|32|128)&~(1|64|512)
    os2.achVendID='NONE'
    font['post'].italicAngle=0 # intrinsic display shapes, not a CSS italic style
    font['post'].formatType=2.0
    font['post'].extraNames=[]
    font['post'].mapping={}
    font['hhea'].caretSlopeRise=1000
    font['hhea'].caretSlopeRun=0
    # Generous line height for Tamil above/below marks and Latin accents.
    font['hhea'].ascent=1100; font['hhea'].descent=-460; font['hhea'].lineGap=0
    os2.sTypoAscender=1100;os2.sTypoDescender=-460;os2.sTypoLineGap=0
    os2.usWinAscent=max(1100,max(getattr(g,'yMax',0) for g in font['glyf'].glyphs.values()));os2.usWinDescent=max(460,-min(getattr(g,'yMin',0) for g in font['glyf'].glyphs.values()))
    os2.recalcUnicodeRanges(font);os2.recalcCodePageRanges(font)
    font['head'].created=font['head'].modified=3879878400
    for tag in ('DSIG','fpgm','prep','cvt ','gasp'):
        if tag in font:del font[tag]
    # Unhinted font: smooth rendering at every size, with smart dropout control.
    from fontTools.ttLib import newTable
    gasp=newTable('gasp'); gasp.version=1; gasp.gaspRange={0xFFFF:0x000F}; font['gasp']=gasp
    prep=newTable('prep'); prep.program=ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]','511','SCANCTRL[ ]','PUSHB[ ]','4','SCANTYPE[ ]']); font['prep']=prep
    meta=newTable('meta'); meta.data={'dlng':'Taml, Latn','slng':'Taml, Latn'}; font['meta']=meta
    font.recalcTimestamp=False

def main():
    font=source_merge()
    shape_glyphs(font); transform_layout(font);name_font(font)
    ttf=ROOT/'fonts/ttf'/f'{PS}.ttf'; web=ROOT/'fonts/webfonts'/f'{PS}.woff2'
    ttf.parent.mkdir(parents=True,exist_ok=True);web.parent.mkdir(parents=True,exist_ok=True)
    font.save(ttf)
    font=TTFont(ttf);font.flavor='woff2';font.recalcTimestamp=False;font.save(web)
    font=TTFont(ttf)
    font.saveXML(ROOT/'sources'/f'{PS}.ttx')
    print(ttf,web)
    print(f'{len(font.getBestCmap())} Unicode mappings, {len(font.getGlyphOrder())} glyphs')
if __name__=='__main__':main()
