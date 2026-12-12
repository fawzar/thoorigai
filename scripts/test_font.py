#!/usr/bin/env python3
"""Check Unicode coverage, sfnt files, OpenType Tamil shaping and WOFF2 parity."""
from pathlib import Path
from fontTools.ttLib import TTFont
from collections import Counter
import ctypes as C
import ctypes.util
import io, unicodedata, json

ROOT=Path(__file__).resolve().parents[1]
TTF=ROOT/'fonts/ttf/FawzarBrush-Bold.ttf'
WOFF=ROOT/'fonts/webfonts/FawzarBrush-Bold.woff2'
UPSTREAM=ROOT/'sources/upstream/NotoSansTamil-Bold.ttf'
VOWELS='அஆஇஈஉஊஎஏஐஒஓஔ'
CONSONANTS='கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ'
SIGNS=['','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ','்']
WORDS=['தமிழ்','எழுத்துரு','முயற்சி','வெற்றி','முன்னேற்றம்','உழைப்பு','இலங்கை','பொத்துவில்','கல்வி','வாழ்க்கை','விளையாட்டு','அறிவியல்','ஸ்ரீ','க்ஷ','க்ஸ','ௐ','௧௨௩௪௫௬௭௮௯௦','Fawzar Brush 0123456789']
class Info(C.Structure):
    _fields_=[('codepoint',C.c_uint32),('mask',C.c_uint32),('cluster',C.c_uint32),('var1',C.c_uint32),('var2',C.c_uint32)]
def harfbuzz():
    lib=C.CDLL(ctypes.util.find_library('harfbuzz') or 'libharfbuzz.so.0')
    for name,restype,args in [
        ('hb_blob_create',C.c_void_p,[C.c_void_p,C.c_uint,C.c_int,C.c_void_p,C.c_void_p]),
        ('hb_face_create',C.c_void_p,[C.c_void_p,C.c_uint]),
        ('hb_font_create',C.c_void_p,[C.c_void_p]),
        ('hb_ot_font_set_funcs',None,[C.c_void_p]),
        ('hb_buffer_create',C.c_void_p,[]),
        ('hb_buffer_add_utf8',None,[C.c_void_p,C.c_char_p,C.c_int,C.c_uint,C.c_int]),
        ('hb_buffer_guess_segment_properties',None,[C.c_void_p]),
        ('hb_shape',None,[C.c_void_p,C.c_void_p,C.c_void_p,C.c_uint]),
        ('hb_buffer_get_glyph_infos',C.POINTER(Info),[C.c_void_p,C.POINTER(C.c_uint)]),
        ('hb_blob_destroy',None,[C.c_void_p]),
        ('hb_face_destroy',None,[C.c_void_p]),
        ('hb_font_destroy',None,[C.c_void_p]),
        ('hb_buffer_destroy',None,[C.c_void_p])]:
        f=getattr(lib,name); f.restype=restype; f.argtypes=args
    return lib
HB=harfbuzz()
class Shaper:
    def __init__(self, data, order):
        self.order=order
        # HB_MEMORY_MODE_DUPLICATE makes the blob own its copy of bytes.
        src=C.create_string_buffer(data)
        self.blob=HB.hb_blob_create(src,len(data),0,None,None)
        self.face=HB.hb_face_create(self.blob,0)
        self.font=HB.hb_font_create(self.face);HB.hb_ot_font_set_funcs(self.font)
    def shape(self,s):
        b=HB.hb_buffer_create(); raw=s.encode('utf8')
        HB.hb_buffer_add_utf8(b,raw,len(raw),0,len(raw));HB.hb_buffer_guess_segment_properties(b)
        HB.hb_shape(self.font,b,None,0)
        n=C.c_uint();result=HB.hb_buffer_get_glyph_infos(b,C.byref(n))
        gids=[result[i].codepoint for i in range(n.value)]
        HB.hb_buffer_destroy(b)
        return [self.order[g] for g in gids]
    def close(self):
        HB.hb_font_destroy(self.font);HB.hb_face_destroy(self.face);HB.hb_blob_destroy(self.blob)
def main():
    t=TTFont(TTF,checkChecksums=2); w=TTFont(WOFF); orig=TTFont(UPSTREAM)
    cmap=t.getBestCmap()
    tamil=[c for c in range(0xB80,0xC00) if unicodedata.category(chr(c))!='Cn']
    assert all(c in cmap for c in tamil), 'Missing assigned Tamil codepoints'
    assert all(c in cmap for c in range(32,127)), 'Missing basic printable ASCII'
    assert all(c in cmap for c in (0x200C,0x200D,0x25CC)), 'Missing joiners/dotted circle'
    assert t.getGlyphOrder()==w.getGlyphOrder()
    assert cmap==w.getBestCmap()
    for tag in ('GSUB','GPOS','GDEF'):
        assert tag in t and tag in w
        assert t.getTableData(tag)==w.getTableData(tag), f'{tag} mismatch'
    for gid in t.getGlyphOrder():
        a=t['glyf'][gid]; b=w['glyf'][gid]
        assert list(a.getCoordinates(t['glyf'])[0])==list(b.getCoordinates(w['glyf'])[0]),gid
        assert t['hmtx'][gid]==w['hmtx'][gid],gid
    # Compare HarfBuzz outputs with original Tamil font on every productive form.
    a=Shaper(TTF.read_bytes(),t.getGlyphOrder())
    b=Shaper(UPSTREAM.read_bytes(),orig.getGlyphOrder())
    w.flavor=None; out=io.BytesIO();w.save(out)
    c=Shaper(out.getvalue(),w.getGlyphOrder())
    texts=list(VOWELS+'ஃ')+[base+sign for base in CONSONANTS for sign in SIGNS]+WORDS
    for s in texts:
        result=a.shape(s)
        assert result and '.notdef' not in result,(s,result)
        assert result==c.shape(s),(s,'WOFF2 shaping mismatch')
        if all(ch==' ' or 0xB80<=ord(ch)<=0xBFF for ch in s):
            assert result==b.shape(s),(s,result,b.shape(s))
        assert a.shape(unicodedata.normalize('NFD',s))==result,(s,'Canonical normalization mismatch')
    for p in (TTF,WOFF):
        assert p.stat().st_size>10000
    a.close();b.close();c.close()
    report={'status':'PASS','assigned_tamil_block_codepoints':len(tamil),'unicode_mappings':len(cmap),
            'glyphs':len(t.getGlyphOrder()),'tested_shaping_strings':len(texts),
            'uyirmei_and_mei_sequences':len(CONSONANTS)*len(SIGNS),
            'basic_ascii':'PASS','tamil_opentype_shaping':'PASS','nfc_nfd_equivalence':'PASS',
            'ttf_woff2_outlines_metrics_layout_parity':'PASS','upstream_tamil_shaping_parity':'PASS',
            'full_google_fonts_qa':'NOT RUN; developer and native-type review still needed'}
    print(json.dumps(report,indent=2))
    (ROOT/'documentation/QA-report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
