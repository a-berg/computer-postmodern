"""Check the serialized prototype, static instancing and FreeType rasterization."""

from hashlib import sha256
from io import BytesIO
from itertools import product

from build_opsz import coordinate
from build_weight import FAMILY, TARGET
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from opsz_sources import INK, SPEC
from PIL import ImageFont


def validate():
    vf = TTFont(TARGET, checkChecksums=2, lazy=False)
    vf.ensureDecompiled()
    expected = {int(code.removeprefix("U+"), 16) for code in SPEC["codepoints"]}
    assert set(vf.getBestCmap()) == expected
    assert len(vf.getGlyphOrder()) == len(expected) + 1
    assert vf.getGlyphOrder()[0] == ".notdef"
    assert vf["OS/2"].fsType == 0 and vf["OS/2"].usWeightClass == 400
    names = vf["name"].getDebugName
    assert names(1) == FAMILY and names(2) == "Regular"
    assert names(5) == "Version 0.110" and names(6) == "ComputerPostmodernTest-Regular"
    assert "Knuth" in names(0) and "Open Font License" in names(13)
    axes = vf["fvar"].axes
    tags = [a.axisTag for a in axes]
    assert tags == ["opsz", "wght", "GRAD"]
    assert [a.AxisTag for a in vf["STAT"].table.DesignAxisRecord.Axis] == tags
    for axis, values in zip(
        axes, [(coordinate(s) for s in (5, 10, 17.28)), (400, 400, 700), (0, 0, 175)]
    ):
        for value, reference in zip(
            (axis.minValue, axis.defaultValue, axis.maxValue), values
        ):
            assert abs(value - reference) < 1 / 65536
    for instance in vf["fvar"].instances:
        assert names(instance.subfamilyNameID)
    raster = ImageFont.truetype(str(TARGET), 72)
    for coords in product(
        *[(a.minValue, (a.minValue + a.maxValue) / 2, a.maxValue) for a in axes]
    ):
        raster.set_variation_by_axes(list(coords))
        static = instantiateVariableFont(vf, dict(zip(tags, coords)))
        buf = BytesIO()
        static.save(buf)
        assert "fvar" not in TTFont(BytesIO(buf.getvalue()))
        fixed = ImageFont.truetype(BytesIO(buf.getvalue()), 72)
        for c in INK:
            for font in (raster, fixed):
                assert font.getmask(c).getbbox(), (coords, c)
    print(
        "27 locations, variable and static rasterization OK",
        sha256(TARGET.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    validate()
