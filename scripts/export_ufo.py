#!/usr/bin/env python3
"""Export editable UFO outlines; the companion TTX preserves full OpenType layout."""
from pathlib import Path
from types import SimpleNamespace
from collections import defaultdict
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOWriter

ROOT=Path(__file__).resolve().parents[1]
def main():
    font=TTFont(ROOT/'fonts/ttf/Thoorigai-Regular.ttf')
    glyf=font['glyf']
    chars=defaultdict(list)
    for cp,name in font.getBestCmap().items(): chars[name].append(cp)
    ufo=ROOT/'sources/Thoorigai-Regular.ufo'
    with UFOWriter(ufo,formatVersion=3) as writer:
        writer.writeInfo(SimpleNamespace(familyName='Thoorigai',styleName='Regular',
            unitsPerEm=1000,ascender=1100,descender=-460,versionMajor=1,versionMinor=0,
            openTypeOS2WeightClass=400,copyright=font['name'].getDebugName(0)))
        writer.writeLib({'public.glyphOrder':font.getGlyphOrder()})
        gs=writer.getGlyphSet()
        for name in font.getGlyphOrder():
            g=glyf[name]; width=font['hmtx'][name][0]
            gs.writeGlyph(name,SimpleNamespace(width=width,unicodes=chars[name]),
                drawPointsFunc=lambda pen,g=g:g.drawPoints(pen,glyf))
        gs.writeContents();writer.writeLayerContents()
    print(f'Exported {len(font.getGlyphOrder())} editable glyphs to {ufo}')
if __name__=='__main__':main()
