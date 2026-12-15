"""Build an isolated grade trial using only CPM masters, without MLModern."""

import build_weight as base
import check_weight
from fontTools.designspaceLib import DesignSpaceDocument
from ufoLib2 import Font

OUT = base.ROOT / "build/grade"
TARGET = OUT / base.TARGET.name
MAXIMUM = 140


def main():
    OUT.mkdir(exist_ok=True)
    ds = DesignSpaceDocument.fromfile(base.OUT / "CPM.designspace")
    axis = ds.getAxis("Grade")
    axis.maximum = MAXIMUM
    for item in ds.sources:
        if not item.location["Grade"]:
            continue
        item.location["Grade"] = MAXIMUM
        item.name = item.name.replace("G25", f"G{MAXIMUM}")
        master = Font.open(item.path.replace("G25.ufo", "G0.ufo"))
        master.info.styleName = item.name
        base.grade(master, MAXIMUM, radius=320)
        item.path = str(OUT / (item.name.replace(" ", "-") + ".ufo"))
        master.save(item.path, overwrite=True)
    for instance in ds.instances:
        if instance.location["Grade"]:
            instance.location["Grade"] = MAXIMUM
            instance.styleName = instance.styleName.replace("25", str(MAXIMUM))
    ds.write(OUT / "CPM.designspace")
    base.compile_designspace(OUT, TARGET)
    template = (base.ROOT / "specimens/review.html").read_text()
    (OUT / "review.html").write_text(
        template.replace('max="25"', f'max="{MAXIMUM}"')
        .replace('value="25"', f'value="{MAXIMUM}"')
        .replace("0.100", "Ensayo GRAD")
    )
    check_weight.main((0, 25, 70, 105, MAXIMUM), OUT, TARGET)


if __name__ == "__main__":
    main()
