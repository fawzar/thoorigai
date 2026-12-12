#!/usr/bin/env python3
"""Build from edited UFO contours + the complete OpenType layout in the TTX.

Do not rename, remove, add or re-encode glyphs without also updating the
companion TTX layout/cmap. Update the TTX anchors when moving mark attachment
points; the UFO is an outline/advance editor source, not an independent
replacement for the Tamil shaping tables.
"""
from pathlib import Path
from types import SimpleNamespace
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader
from fontTools.pens.ttGlyphPen import TTGlyphPointPen
from fontTools.misc.roundTools import otRound
ROOT=Path(__file__).resolve().parents[1]
def main():
    font=TTFont(recalcTimestamp=False)
    font.importXML(ROOT/'sources/Thoorigai-Regular.ttx')
    with UFOReader(ROOT/'sources/Thoorigai-Regular.ufo') as reader:
        gs=reader.getGlyphSet()
        assert set(gs.keys())==set(font.getGlyphOrder()), 'Glyph set changed; update companion TTX'
        for name in font.getGlyphOrder():
            obj=SimpleNamespace(unicodes=[],width=0)
            pen=TTGlyphPointPen(glyphSet=None)
            gs.readGlyph(name,obj,pen)
            assert sorted(obj.unicodes or [])==sorted(cp for cp,g in font.getBestCmap().items() if g==name), f'Encoding changed: {name}'
            glyph=pen.glyph()
            font['glyf'][name]=glyph
            glyph.recalcBounds(font['glyf'])
            font['hmtx'][name]=(otRound(obj.width or 0), getattr(glyph,'xMin',0) if glyph.numberOfContours else font['hmtx'][name][1])
    ttf=ROOT/'fonts/ttf/Thoorigai-Regular.ttf'
    font.save(ttf)
    font=TTFont(ttf,recalcTimestamp=False)
    font.flavor='woff2';font.save(ROOT/'fonts/webfonts/Thoorigai-Regular.woff2')
    print('Built distribution fonts from UFO + TTX sources.')
if __name__=='__main__':main()
