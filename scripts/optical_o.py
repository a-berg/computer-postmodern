"""Optical-size pilot for lowercase o. All design coordinates in TeX points."""
import json
import os

import numpy as np
import pathops
from PIL import Image, ImageDraw, ImageFont
from fontTools.cu2qu.ufo import fonts_to_quadratic
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
from ufoLib2 import Font

from cm_contours import comparison, read_gf, reconstruct_round_glyph, render, trace
from experiment_contours import canonical_glyph, run
from inventory_cm import ROOT, SOURCE

OUT = ROOT / 'build/optical-o'
SIZES = (5, 6, 7, 8, 9, 10, 12, 17.28)
BASE = (5, 10, 17.28)
UPM = 4000


def reference(name, size, resolution):
    job = f'cpmo-{name}-{resolution}'
    mode = (r'\mode_def cpmo = proofing:=0; fontmaking:=0; tracingtitles:=0; '
            'pixels_per_inch:=1000; blacker:=0; fillin:=0; o_correction:=1; enddef; '
            'mode:=cpmo; let origship=shipit; def shipit=if charcode=111: origship; fi enddef; '
            f'mag:=(72.27/{size:g})*({resolution}/1000); input {name}')
    source = ROOT / SOURCE
    run(['mf', '-halt-on-error', '-interaction=nonstopmode', f'-jobname={job}', mode],
        OUT, dict(os.environ, MFINPUTS=str(source)+os.pathsep, max_print_line='10000'))
    if str(source / f'{name}.mf') not in (OUT / f'{job}.log').read_text().replace('\n',''):
        raise RuntimeError('Unexpected MF source')
    return read_gf(next(OUT.glob(f'{job}.*gf')))[111]


def compile_trial(masters, sizes, label):
    ds = DesignSpaceDocument()
    ds.addAxisDescriptor(name='OpticalSize', tag='opsz', minimum=5, default=10, maximum=17.28)
    fonts = [Font.open(masters[s]) for s in sizes]
    fonts_to_quadratic(fonts, max_err=0.25, reverse_direction=True)
    for size, font in zip(sizes, fonts):
        fb = FontBuilder(UPM, isTTF=True)
        fb.setupGlyphOrder(['.notdef', 'o'])
        fb.setupCharacterMap({111:'o'})
        pen = TTGlyphPen(None)
        font['o'].draw(pen)
        glyph = pen.glyph()
        fb.setupGlyf({'.notdef':TTGlyphPen(None).glyph(), 'o':glyph})
        fb.setupHorizontalMetrics({'.notdef':(2000,0), 'o':(round(font['o'].width),glyph.xMin)})
        fb.setupHorizontalHeader(ascent=3200, descent=-800)
        fb.setupNameTable({'familyName':f'Computer Postmodern Pilot {label}', 'styleName':'Regular',
                           'copyright':'Research drawing derived from Computer Modern by D. E. Knuth.'})
        fb.setupOS2(sTypoAscender=3200, sTypoDescender=-800, usWinAscent=3200, usWinDescent=800)
        fb.setupPost()
        ds.addSourceDescriptor(name=f'optical-{size}', location={'OpticalSize':size}, font=fb.font)
    vf, _, _ = build(ds)
    target = OUT / f'Pilot-{label}.ttf'
    vf.save(target)
    return TTFont(target)


def instance(vf, size):
    font = instantiateVariableFont(vf, {'opsz':size})
    p = pathops.Path()
    font.getGlyphSet()['o'].draw(p.getPen())
    p = p.transform(1000/UPM, 0, 0, 1000/UPM, 0, 0)
    if len(list(pathops.simplify(p).contours)) != 2 or p.area <= 0:
        raise ValueError(f'Bad topology at {size}')
    return p, font['hmtx']['o'][0]*1000/UPM


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT/'docs/data/cm-reference-metrics.json').read_text())
    metrics = {round(m['design_size_tex_pt'], 2):m for m in data['fonts'] if m['name'].startswith('cmr')}
    masters, refs, widths = {}, {}, {}
    for size in SIZES:
        m = metrics[size]
        name = m['name']
        widths[size] = m['advance_per_design_size']['o']*1000
        frame = reference(name, size, 2048)
        traced = trace(frame, 2048, OUT, name)
        refs[size] = reference(name, size, 1536)
        refs[size]["image"] = np.pad(refs[size]["image"], ((0, 0), (100, 100)))
        refs[size]["xmin"] -= 100
        fitted, _ = reconstruct_round_glyph(traced, pieces_per_quadrant=3)
        f = Font()
        f.info.unitsPerEm = UPM
        f.info.familyName = 'Computer Postmodern Pilot'
        f.info.styleName = f'Optical {size}'
        scale = UPM/1000
        canonical_glyph(f, 'o', fitted.transform(scale,0,0,scale,0,0), widths[size]*scale)
        masters[size] = OUT / f'Pilot-{name}.ufo'
        f.save(masters[size], overwrite=True)

    sheet = Image.new('RGB',(1120,830),'white')
    d = ImageDraw.Draw(sheet)
    title = ImageFont.load_default(size=20)
    d.text((20,12),'Computer Postmodern   /   opsz      Black: shared ink    Red: CM only    Blue: pilot only',font=title,fill='black')
    rows = []
    for trial, sizes in enumerate((BASE, SIZES)):
        vf = compile_trial(masters, sizes, len(sizes))
        for s in np.linspace(5,17.28,65):
            instance(vf, float(s))
        for i, size in enumerate(SIZES):
            path, width = instance(vf, size)
            frame = refs[size]
            actual = render(path, frame, 1536)
            if actual[:, [0, -1]].any() or actual[[0, -1], :].any():
                raise ValueError("Clipped raster")
            score = comparison(actual, frame['image'])['iou']
            delta = width-widths[size]
            if size in sizes and (abs(delta) > 500/UPM or score < 0.985):
                raise ValueError(f"Master regression at {size}")
            rows.append(dict(masters=len(sizes), opsz=size, iou=round(score,6),
                             advance_error_per_1000=round(delta,4)))
            x, y = 20+i%4*275, 55+trial*385+i//4*190
            d.text((x,y),f'{len(sizes)} masters / {size:g} pt / {score:.1%}',font=title,fill='black')
            a, b = actual>127, frame['image']>127
            rgb = np.full((*a.shape,3),255,np.uint8)
            rgb[a&b], rgb[a&~b], rgb[b&~a] = (28,28,28),(25,90,225),(220,40,40)
            panel = Image.fromarray(rgb)
            sheet.paste(panel.resize(tuple(round(v/5) for v in panel.size),Image.Resampling.LANCZOS),(x,y+30))
    sheet.save(OUT/'comparison.png')
    (OUT/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:
        print(row)


if __name__ == '__main__':
    main()
