"""Test the offline font data, style controls and local feedback serializer."""

import json
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image
from reader_study import OUT, ROOT

# Exercise the real event handlers with a synthetic record, without downloading.
TEST = """
(async ()=>{
 const check=(v)=>{if(!v)throw Error('Reader check failed')};
 let blob;
 window.Blob=class {constructor(parts){this.content=parts.join('')}};
 window.addEventListener('unhandledrejection',e=>document.body.innerText=String(e.reason)+e.reason.stack);
 URL.createObjectURL=b=>{blob=b;return 'blob:test'};
 HTMLAnchorElement.prototype.click=()=>{};
 for(const id of ['region','reader','app','word','notes'])el(id).value='sample';
 for(const style of ['Italic','Regular']){
  for(const w of [400,700]){
   el('weight').value=w;
   el('style').value=style;
   if(!data.pilot){el('optical').value='17.28';el('caps').value='all-small-caps'}
   await render();
   check(shown && document.querySelectorAll('.sample').length===3);
   for(const g of grades){
    el('grade').value=g;
    el('review').requestSubmit();
    const r=JSON.parse(blob.content);
    const key=data.pilot?[style,w,g].join('-'):style+'-400-0';
    check(r.sha256===data.fonts[key].sha256 && r.key===key);
    check(r.style===style && r.weight===w && r.grade===g);
    check(r.language===data.tag && r.feedback==='sample' && r.compared.length===3);
    check(data.pilot?r.opsz===null:r.caps==='all-small-caps' && r.opsz>17);
    check(document.fonts.check('16px CPM'+key));
   }
  }
 }
 document.body.style.background='#00ff00';
})()
"""


def check(path, folder):
    text = path.read_text()
    data = json.loads(text.split("const data=", 1)[1].split(";\nconst el=", 1)[0])
    assert data["tag"] == path.stem
    for f in data["fonts"].values():
        assert sha256(b64decode(f["bytes"], validate=True)).hexdigest() == f["sha256"]
    sample = folder / path.name
    sample.write_text(text.replace("render();\n</script>", TEST + "\n</script>"))
    shot = folder / (path.stem + ".png")
    run(
        [
            "firefox",
            "--headless",
            "--no-remote",
            "--profile",
            folder,
            "--window-size",
            "720,540",
            "--screenshot",
            shot,
            sample.as_uri(),
        ],
        timeout=60,
        check=True,
    )
    with Image.open(shot) as im:
        assert im.getpixel((1, 1))[:3] == (0, 255, 0), path
    print(path.name, "passed", flush=True)


def validate(folder=OUT):
    files = [
        folder / (tag + ".html")
        for tag in json.loads((ROOT / "docs/data/languages.json").read_text())
    ]
    with TemporaryDirectory(dir=folder) as tmp:
        for path in files:
            check(path, Path(tmp))
    with ZipFile(
        folder / "ComputerPostmodern-readers.zip", "w", compression=ZIP_DEFLATED
    ) as z:
        for path in [folder / "index.html", *files]:
            z.write(path, path.name)


if __name__ == "__main__":
    validate()
