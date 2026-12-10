"""Independent checks of baseline placement, GF opcodes and contour topology."""
import struct
import tempfile
from pathlib import Path
import unittest

import numpy as np
import pathops

from cm_contours import read_gf, render, trace, reconstruct_round_glyph, signature, comparison


class ContourTests(unittest.TestCase):
    def test_gf_offsets_paint_new_rows(self):
        # Three known rows, with a negative horizontal bearing and descender.
        fixture = bytes([247,131,0,67]) + struct.pack('>6i',65,-1,-2,1,-1,1)
        fixture += bytes([0,2,74,1,75,2,69,248])
        with tempfile.TemporaryDirectory() as directory:
            filename=Path(directory)/'fixture.gf';filename.write_bytes(fixture)
            glyph=read_gf(filename)[65]
        expected=np.array([[255,255,0,0],[255,0,0,0],[0,255,255,0]],dtype=np.uint8)
        np.testing.assert_array_equal(glyph['image'][8:-8,8:-8],expected)
        self.assertEqual((glyph['xmin'],glyph['ymax']),(-10,9))

    def test_trace_roundtrip_preserves_origin_and_scale(self):
        path=pathops.Path();path.moveTo(12,5);path.lineTo(41,5);path.lineTo(41,32);path.lineTo(12,32);path.close()
        frame={'xmin':-8,'ymax':47,'image':np.zeros((64,64),dtype=np.uint8)}
        frame['image']=render(path,frame,1000)
        with tempfile.TemporaryDirectory() as directory:
            traced=trace(frame,1000,directory,'rectangle')
        self.assertGreater(comparison(render(traced,frame,1000),frame['image'])['iou'],.99)
        self.assertTrue(np.allclose(traced.bounds,(12,5,41,32),atol=.2))

    def test_round_reconstruction_fixed_topology(self):
        k=.5522847498307936
        def oval(rx,ry):
            p=pathops.Path();p.moveTo(0,ry)
            p.cubicTo(k*rx,ry,rx,k*ry,rx,0)
            p.cubicTo(rx,-k*ry,k*rx,-ry,0,-ry)
            p.cubicTo(-k*rx,-ry,-rx,-k*ry,-rx,0)
            p.cubicTo(-rx,k*ry,-k*rx,ry,0,ry);p.close();return p
        ring=pathops.op(oval(250,220),oval(180,190),pathops.PathOp.DIFFERENCE)
        rebuilt,error=reconstruct_round_glyph(ring)
        self.assertLess(error,.3)
        self.assertEqual(len(list(rebuilt.contours)),2)
        self.assertEqual([len(x) for x in signature(rebuilt)],[34,34])
        self.assertLess(abs(rebuilt.area-ring.area)/ring.area,.002)


if __name__=='__main__': unittest.main()
