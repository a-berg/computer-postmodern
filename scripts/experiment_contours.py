#!/usr/bin/env python3
"""Compare mfplain vector extraction and Potrace against neutral METAFONT."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np
import pathops
from PIL import Image, ImageDraw, ImageFont
from ufoLib2 import Font
from fontTools.pens.recordingPen import RecordingPen, lerpRecordings, replayRecording
from fontTools.pens.areaPen import AreaPen
from fontTools.varLib import interpolatable

from inventory_cm import ROOT, SOURCE, inventory
from cm_contours import read_gf, vector_path, render, trace, signature, comparison, save_svg, reconstruct_round_glyph

FONTS = ('cmr5', 'cmr10', 'cmr17', 'cmb10')
GLYPHS = 'Hnoea'


def run(command, directory, environment):
    p = subprocess.run(command, cwd=directory, env=environment,
                       capture_output=True, text=True, timeout=120)
    if p.returncode:
        raise RuntimeError(f'{command[0]} failed: {p.stdout[-3000:]}\n{p.stderr[-1000:]}')
    return p.stdout


def canonical_glyph(font, character, path, width):
    glyph = font.newGlyph(character)
    glyph.width = width
    glyph.unicode = ord(character)
    path.draw(glyph.getPen())
    # Order outer boundaries before holes, then normalize start nodes.
    def area(contour):
        pen = AreaPen(None); contour.draw(pen); return abs(pen.value)
    glyph.contours.sort(key=area, reverse=True)
    for contour in glyph.contours:
        candidates = [i for i,p in enumerate(contour.points) if p.type is not None]
        start = max(candidates, key=lambda i:(contour.points[i].y, contour.points[i].x))
        contour.points[:] = contour.points[start:] + contour.points[:start]
    return glyph


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'build/issue3/results')
    args = parser.parse_args()
    output = args.output.resolve(); output.mkdir(parents=True, exist_ok=True)
    source = (ROOT/SOURCE).resolve()
    for folder in (ROOT/'sources/upstream/computer-modern',ROOT/'sources/upstream/metapost'):
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,filename=line.split('  ',1)
            if hashlib.sha256((folder/filename).read_bytes()).hexdigest()!=expected:
                raise RuntimeError(f'Upstream checksum mismatch: {filename}')
    env = {**os.environ, 'MFINPUTS': str(source)+os.pathsep, 'max_print_line':'10000',
           'CPM_SOURCE':str(source), 'CPM_WORK':str(output),
           'CPM_MPINPUTS':str(ROOT/'sources/upstream/metapost')}
    parameters = {f['name']:f for f in inventory(ROOT)['fonts']}
    reference_metrics = {f['name']:f for f in json.loads((ROOT/'docs/data/cm-reference-metrics.json').read_text())['fonts']}
    results = {'schema_version':1, 'glyphs':GLYPHS, 'fonts':list(FONTS),
               'method':'mfplain vector boolean operations at 2048 ppem vs Potrace tracing; MF reference at 1024 and 2048 pixels per design size; o-only shared-extrema reconstruction',
               'coordinate_note':'1000 units per source design size; mfplain bp conversion .99626; no per-glyph alignment of methods to MF. Reconstructed o is fitted to Potrace with common extremum landmarks.',
               'measurements':[], 'compatibility':{}, 'interpolations':[], 'reconstruction':[]}
    paths = {}; references = {}; ufonts = {}
    for name in FONTS:
        env['CPM_FONT'] = name
        env['CPM_DESIGN'] = str(parameters[name]['design_size_tex_pt'])
        env['CPM_PPEM'] = '2048'
        run(['luatex','--luaonly',str(ROOT/'scripts/extract_cm_vectors.lua')],output,env)
        raw = json.loads((output/f'{name}-vectors.json').read_text())
        direct = {g['character']:vector_path(g, parameters[name]['design_size_tex_pt']) for g in raw['glyphs']}
        ufont = Font(); ufont.info.familyName = 'Computer Postmodern Research'; ufont.info.styleName = name
        ufont.info.unitsPerEm = 1000
        ufont.info.copyright = 'Experimental contours derived from Computer Modern by D. E. Knuth; original notices and renaming conditions retained. Not a released OFL font.'
        ufont.lib['org.computerpostmodern.research'] = {'source':parameters[name]['source'], 'sha256':parameters[name]['sha256'], 'status':'Experimental; no final axis mapping'}
        ufonts[name] = ufont
        paths[name] = {'direct':direct, 'trace':{}, 'reconstructed':{}}
        for character in GLYPHS:
            width = reference_metrics[name]['advance_per_design_size'][character]*1000
            canonical_glyph(ufont, character, direct[character], width)
            save_svg(direct[character],output/f'{name}-{character}-direct.svg',width)
        for ppem in (1024,2048):
            mode = (f'\\mode_def cpmraster = proofing:=0; fontmaking:=0; tracingtitles:=0; pixels_per_inch:=1000; '
                    'blacker:=0; fillin:=0; o_correction:=1; enddef; mode:=cpmraster; '
                    'let cpmoriginalshipit=shipit; def shipit=if (charcode=72) or (charcode=110) or (charcode=111) or (charcode=101) or (charcode=97): cpmoriginalshipit; fi enddef; '
                    f'mag:=(72.27/{parameters[name]["design_size_tex_pt"]:g})*({ppem}/1000); input {name}')
            job = f'cpmprobe-{name}-{ppem}'
            run(['mf','-halt-on-error','-interaction=nonstopmode',f'-jobname={job}',mode],output,env)
            log = (output/f'{job}.log').read_text().replace('\n','')
            if str(source/f'{name}.mf') not in log: raise RuntimeError('MF source mismatch')
            bitmap = read_gf(next(output.glob(f'{job}.*gf')))
            if set(bitmap) != set(map(ord,GLYPHS)): raise RuntimeError('Unexpected GF glyph set')
            for character in GLYPHS:
                frame = bitmap[ord(character)]
                traced = trace(frame,ppem,output,f'{name}-{character}-{ppem}-trace')
                vector = direct[character]
                results['measurements'].append({'font':name,'glyph':character,'ppem':ppem,
                   'direct':comparison(render(vector,frame,ppem),frame['image']),
                   'trace':comparison(render(traced,frame,ppem),frame['image']),
                   'direct_signature':signature(vector),'trace_signature':signature(traced)})
                if ppem == 2048:
                    references[name,character] = frame
                    paths[name]['trace'][character] = traced
                    if character=='o':
                        fitted,error=reconstruct_round_glyph(traced)
                        paths[name]['reconstructed']['o']=fitted
                        save_svg(fitted,output/f'{name}-o-reconstructed.svg')
                        results['reconstruction'].append({'font':name,'glyph':'o','max_sample_fit_error_units':error,'against_mf':comparison(render(fitted,frame,ppem),frame['image'])})
        ufont.save(output/f'cpmprobe-{name}.ufo',overwrite=True)
    for method in ('direct','trace','reconstructed'):
        selected=list(GLYPHS) if method!='reconstructed' else ['o']
        sets=[]
        if method=='direct':
            sets=[ufonts[name] for name in FONTS]
        else:
            for name in FONTS:
                font=Font()
                for character in selected: canonical_glyph(font,character,paths[name][method][character],reference_metrics[name]['advance_per_design_size'][character]*1000)
                sets.append(font)
        issues = interpolatable.test(sets,glyphs=selected,names=list(FONTS))
        results['compatibility'][method] = issues
        if method=='reconstructed' and issues:
            raise RuntimeError('Reconstructed o is no longer compatible: '+str(issues))
        if method=='reconstructed':
            for name,font in zip(FONTS,sets):
                font.info.familyName='Computer Postmodern Research';font.info.styleName=name+'-compatible-o';font.info.unitsPerEm=1000
                font.info.copyright=ufonts[name].info.copyright
                font.lib['org.computerpostmodern.research']=dict(ufonts[name].lib['org.computerpostmodern.research'])
                font.save(output/f'cpmprobe-{name}-compatible-o.ufo',overwrite=True)
        for character in selected:
            recordings=[]
            for name in ('cmr5','cmr10','cmr17'):
                pen=RecordingPen();sets[FONTS.index(name)][character].draw(pen);recordings.append(pen.value)
            types = [[(op,len(points)) for op,points in r] for r in recordings]
            if types[0]==types[1]==types[2]:
                for left,right in ((0,1),(1,2)):
                    for factor in (.25,.5,.75):
                        p=pathops.Path()
                        recording=list(lerpRecordings(recordings[left],recordings[right],factor))
                        replayRecording(recording,p.getPen())
                        clean=pathops.simplify(p)
                        if method=='reconstructed' and (len(list(clean.contours))!=2 or p.area<=0):
                            raise RuntimeError('Unexpected topology in reconstructed interpolation')
                        results['interpolations'].append({'method':method,'glyph':character,'masters':[('cmr5','cmr10','cmr17')[i] for i in (left,right)],'factor':factor,'contours_before':len(list(p.contours)),'contours_after':len(list(clean.contours)),'area':p.area})
                        save_svg(p,output/f'interpolation-{method}-{character}-{left}{right}-{factor}.svg')
    # Raster overlays: black agreement, red MF-only ink, blue vector-only ink.
    canvas=Image.new('RGB',(1400,4*310+100),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf',20) if Path('/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf').exists() else ImageFont.load_default(size=20)
    draw.text((25,15),'CM original (MF) vs direct vector extraction: H n o e a',fill='black',font=font)
    draw.text((25,45),'Black: overlap   Red: MF only   Blue: vector only | no per-glyph alignment',fill='black',font=font)
    for row,name in enumerate(FONTS):
        for column,character in enumerate(GLYPHS):
            frame=references[name,character];ref=frame['image']>127;vec=render(paths[name]['direct'][character],frame,2048)>127
            overlay=np.full((*ref.shape,3),255,dtype=np.uint8)
            overlay[ref&vec]=[30,30,30];overlay[ref&~vec]=[215,45,45];overlay[vec&~ref]=[35,95,220]
            panel=Image.fromarray(overlay);panel.thumbnail((230,245),Image.Resampling.LANCZOS)
            x=25+column*275;y=100+row*310
            draw.text((x,y),f'{name} / {character}',fill='black',font=font);canvas.paste(panel,(x,y+30))
    canvas.save(output/'comparison.png')
    # Same-scale visual proof of the compatible o, including intermediate drawings.
    from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor
    sheet=Image.new('RGB',(1400,950),'white');draw=ImageDraw.Draw(sheet)
    draw.text((25,15),'Compatible o: original CM -> trace -> shared-extrema cubic reconstruction',fill='black',font=font)
    draw.text((25,45),'Top: magnified MF overlays. Below: interpolated contours shown at a fixed display scale.',fill='black',font=font)
    for column,name in enumerate(FONTS):
        frame=references[name,'o'];ref=frame['image']>127
        fitted=paths[name]['reconstructed']['o'];vec=render(fitted,frame,2048)>127
        overlay=np.full((*ref.shape,3),255,dtype=np.uint8)
        overlay[ref&vec]=[30,30,30];overlay[ref&~vec]=[215,45,45];overlay[vec&~ref]=[35,95,220]
        panel=Image.fromarray(overlay);panel.thumbnail((230,245),Image.Resampling.LANCZOS)
        x=25+column*275;draw.text((x,90),name,fill='black',font=font);sheet.paste(panel,(x,120))
    for row,(left,right) in enumerate((('cmr5','cmr10'),('cmr10','cmr17'))):
        records=[]
        for name in (left,right):
            pen=RecordingPen();f=Font.open(output/f'cpmprobe-{name}-compatible-o.ufo');f['o'].draw(pen);records.append(pen.value)
        for column,factor in enumerate((0,.25,.5,.75,1)):
            path=pathops.Path();replayRecording(list(lerpRecordings(*records,factor)),path.getPen())
            frame={'image':np.zeros((600,840),dtype=np.uint8),'xmin':-70,'ymax':520}
            raster=render(path,frame,1000)
            panel=Image.fromarray(255-raster).convert('RGB');panel=panel.resize((252,180),Image.Resampling.LANCZOS)
            x=25+column*275;y=400+row*260
            draw.text((x,y),f'{left} -> {right} / t={factor:g}',fill='black',font=font);sheet.paste(panel,(x,y+30))
    sheet.save(output/'compatible-o.png')
    designspace=DesignSpaceDocument()
    axis=AxisDescriptor();axis.name='OpticalSize';axis.tag='opsz';axis.minimum=5;axis.default=10;axis.maximum=17.28
    designspace.addAxis(axis)
    for name in ('cmr5','cmr10','cmr17'):
        master=SourceDescriptor();master.name=name;master.path=str(output/f'cpmprobe-{name}-compatible-o.ufo')
        master.location={'OpticalSize':parameters[name]['design_size_tex_pt']};designspace.addSource(master)
    designspace.lib['org.computerpostmodern.research']='Nominal optical coordinates for the o-only experiment; not the final opsz mapping or axis range.'
    designspace.write(output/'cpmprobe-compatible-o.designspace')

    # Dependency and upstream provenance, without machine-specific absolute paths.
    results['versions']={'pathops':pathops.__version__,'numpy':np.__version__,
        'metafont':run(['mf','--version'],output,env).splitlines()[0],
        'luatex':run(['luatex','--version'],output,env).splitlines()[0],
        'potrace':run(['potrace','--version'],output,env).splitlines()[0], 'mplib':raw['mplib_version']}
    import fontTools, cairo, PIL, ufoLib2, platform
    results['versions'].update(fonttools=fontTools.__version__,cairo=cairo.version,pillow=PIL.__version__,ufolib2=ufoLib2.__version__,python=platform.python_version())
    results['source_hashes']={name:parameters[name]['sha256'] for name in FONTS}
    results['mfplain_sha256']=hashlib.sha256((ROOT/'sources/upstream/metapost/mfplain.mp').read_bytes()).hexdigest()
    (output/'report.json').write_text(json.dumps(results,indent=2)+'\n')
    for method in ('direct','trace'):
        values=[m[method]['iou'] for m in results['measurements']]
        print(method,'IoU',min(values),max(values),'incompatible glyphs',list(results['compatibility'][method]))
    print('interpolations',len(results['interpolations']),'output',output)


if __name__=='__main__': main()
