#!/usr/bin/env python3
"""Build equal-size optical specimens from supplied CM METAFONT originals."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from inventory_cm import ROOT, SOURCE, inventory

FONTS = (('cmr5', 'cmfive'), ('cmr6', 'cmsix'), ('cmr7', 'cmseven'),
         ('cmr8', 'cmeight'), ('cmr9', 'cmnine'), ('cmr10', 'cmten'),
         ('cmr12', 'cmtwelve'), ('cmr17', 'cmseventeen'))
DPI = 1200


def run(command, cwd, environment):
    result = subprocess.run(command, cwd=cwd, env=environment,
                            capture_output=True, text=True, timeout=120)
    if result.returncode:
        raise RuntimeError(f'{command[0]} failed:\n{result.stdout[-4000:]}\n{result.stderr[-2000:]}')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--text', default='Hamburgerfontsiv', help='Sample text (plain Latin letters, digits and basic punctuation)')
    parser.add_argument('--size', type=float, default=32, help='Common output size in TeX points (default: 32)')
    parser.add_argument('--output', type=Path, default=ROOT / 'build/specimens/optical-sizes.pdf')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9 .,;:!?()\-]+', args.text) or not args.text.strip():
        parser.error('Text must use plain Latin letters, digits, spaces or .,;:!?()- (no TeX commands)')
    if not 0 < args.size <= 48:
        parser.error('Use an output size greater than 0 and at most 48 TeX points for this one-page sheet')
    for executable in ('mf', 'gftopk', 'pdftex'):
        if shutil.which(executable) is None:
            parser.error(f'Required system tool not found: {executable}')
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    source = (ROOT / SOURCE).resolve()
    sources = {f['name']: f for f in inventory(ROOT)['fonts']}
    metadata = {'text': args.text, 'output_size_tex_pt': args.size,
                'base_dpi': DPI, 'blacker': 0, 'fillin': 0, 'o_correction': 1,
                'method': 'Original MF -> GF -> PK -> PDF Type 3; no outline conversion',
                'fonts': [], 'tools': {}}
    with tempfile.TemporaryDirectory(prefix='cpm-optical-') as name:
        temporary = Path(name)
        environment = {**os.environ, 'MFINPUTS': str(source) + os.pathsep,
                       'TFMFONTS': str(temporary) + os.pathsep,
                       'PKFONTS': str(temporary) + '//' + os.pathsep,
                       'TEXINPUTS': str(temporary) + os.pathsep,
                       'max_print_line': '10000', 'MKTEXPK': '0', 'MKTEXTFM': '0'}
        config = [f'\\def\\SpecimenText{{{args.text}}}', f'\\def\\SpecimenBody{{{args.size:g}}}']
        rows = []
        for font, control in FONTS:
            design = sources[font]['design_size_tex_pt']
            job = f'cpmref-{font}'
            command = (f'\\mode_def cpmoptical = proofing:=0; fontmaking:=1; tracingtitles:=0; '
                       f'pixels_per_inch:={DPI}; blacker:=0; fillin:=0; o_correction:=1; enddef; '
                       f'mode:=cpmoptical; mag:={args.size:g}/{design:g}; input {font}')
            run(['mf', '-halt-on-error', '-interaction=nonstopmode', '-recorder', f'-jobname={job}', command], temporary, environment)
            log = (temporary / f'{job}.log').read_text().replace('\n', '')
            for filename in (f'{font}.mf', 'cmbase.mf', 'roman.mf', 'romanl.mf', 'romanu.mf'):
                if str(source / filename) not in log:
                    raise RuntimeError(f'Supplied source not verified: {filename}')
            gfs = list(temporary.glob(f'{job}.*gf'))
            if len(gfs) != 1:
                raise RuntimeError(f'Expected one GF for {font}, found {gfs}')
            pk = gfs[0].with_name(gfs[0].name[:-2] + 'pk')
            run(['gftopk', str(gfs[0]), str(pk)], temporary, environment)
            config.append(f'\\font\\{control}={job} at {args.size:g}pt')
            rows.append(f'\\specimen{{{font}}}{{{design:g}}}{{\\{control}}}')
            metadata['fonts'].append({'driver': font, 'jobname': job,
                                      'design_size_tex_pt': design,
                                      'driver_sha256': sources[font]['sha256'],
                                      'pk': pk.name})
        config.append('\\def\\SpecimenRows{' + '\n'.join(rows) + '}')
        (temporary / 'specimen-config.tex').write_text('\n'.join(config) + '\n')
        shutil.copyfile(ROOT / 'specimens/optical-sizes.tex', temporary / 'optical-sizes.tex')
        run(['pdftex', '-no-shell-escape', '-no-mktex=pk', '-halt-on-error', '-interaction=nonstopmode', '-recorder', 'optical-sizes.tex'], temporary, environment)
        log = (temporary / 'optical-sizes.log').read_text()
        if any(message in log for message in ('Overfull', 'Missing character', 'pdfTeX warning')):
            raise RuntimeError('Specimen has layout, glyph or font warnings:\n' + log[-4000:])
        recorder = (temporary / 'optical-sizes.fls').read_text()
        for font in metadata['fonts']:
            if font['pk'] not in recorder:
                raise RuntimeError(f"PDF did not load our bitmap: {font['pk']}")
        shutil.copyfile(temporary / 'optical-sizes.pdf', output)
        for executable in ('mf', 'pdftex'):
            metadata['tools'][executable] = run([executable, '--version'], temporary, environment).splitlines()[0]
    metadata['pdf_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix('.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(f'Created {output} and metadata; verified all eight original-source PK fonts were loaded.')


if __name__ == '__main__':
    main()
