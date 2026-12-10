"""Small research helpers for original GF bitmaps and MetaPost contour operations."""
from pathlib import Path
import xml.etree.ElementTree as ET

import cairo
import numpy as np
import pathops
from fontTools.pens.cairoPen import CairoPen
from fontTools.pens.svgPathPen import SVGPathPen


def read_gf(filename):
    """Decode the GF paint/skip/new-row instructions; preserve baseline coordinates."""
    data = Path(filename).read_bytes()
    position = 0
    result = {}
    image = None
    def number(n, signed=False):
        nonlocal position
        value = int.from_bytes(data[position:position+n], 'big', signed=signed)
        position += n
        return value
    while position < len(data):
        op = number(1)
        if op == 247:
            if number(1) != 131:
                raise ValueError('Not a GF font')
            length = number(1); position += length
        elif op in (67, 68):
            if op == 67:
                character = number(4, True); number(4, True)
                xmin, xmax, ymin, ymax = [number(4, True) for _ in range(4)]
            else:
                character = number(1)
                dx, xmax, dy, ymax = [number(1) for _ in range(4)]
                xmin, ymin = xmax-dx, ymax-dy
            image = np.zeros((ymax-ymin+1, xmax-xmin+1), dtype=np.uint8)
            x, y, black = xmin, ymax, False
        elif 0 <= op <= 66:
            count = op if op < 64 else number(op-63)
            if black and count:
                if image is None or not (xmin <= x <= x+count-1 <= xmax and ymin <= y <= ymax):
                    raise ValueError('GF paint outside character bounds')
                image[ymax-y, x-xmin:x-xmin+count] = 255
            x += count
            black = not black
        elif op == 69:
            result[character % 256] = {'image': np.pad(image, 8), 'xmin': xmin-8, 'ymax': ymax+8}
            image = None
        elif 70 <= op <= 73:
            y -= (number(op-70) if op > 70 else 0)+1
            x, black = xmin, False
        elif 74 <= op <= 238:
            y -= 1; x, black = xmin+op-74, True
        elif 239 <= op <= 242:
            length = number(op-238); position += length
        elif op == 243:
            position += 4
        elif op == 244:
            pass
        elif op == 248:
            break
        else:
            raise ValueError(f'Unexpected GF opcode {op} at {position-1}')
    return result


def knot_path(knots):
    path = pathops.Path()
    if not knots:
        return path
    path.moveTo(knots[0]['x_coord'], knots[0]['y_coord'])
    for first, last in zip(knots, knots[1:]+knots[:1]):
        path.cubicTo(first['right_x'], first['right_y'], last['left_x'], last['left_y'], last['x_coord'], last['y_coord'])
    path.close()
    return path


def vector_path(glyph, design):
    result = pathops.Path()
    scale = 1000 / (design * .99626)  # mfplain's explicit TeX-pt to bp conversion
    for obj in glyph['objects']:
        if obj['type'] != 'fill' or obj.get('htap'):
            raise ValueError('Unsupported MetaPost operation in selected glyph')
        path = knot_path(obj['path'])
        info = obj.get('pen_info')
        if info and info['width']:
            if any(info[k] != expected for k, expected in [('sx',1),('sy',1),('rx',0),('ry',0),('tx',0),('ty',0)]):
                raise ValueError('Elliptical pens need a separate expansion implementation')
            stroke = knot_path(obj['path'])
            stroke.stroke(info['width'], pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, obj.get('miterlimit', 10))
            stroke.convertConicsToQuads(.00001)
            path = pathops.op(path, stroke, pathops.PathOp.UNION)
        color = obj.get('color', [0,0,0])
        if color not in ([0,0,0], [1,1,1]):
            raise ValueError('Unexpected color in monochrome glyph')
        operation = pathops.PathOp.UNION if color == [0,0,0] else pathops.PathOp.DIFFERENCE
        result = pathops.op(result, path, operation)
    result = result.transform(scale, 0, 0, scale, 0, 0)
    return pathops.simplify(result, keep_starting_points=True)


def render(path, frame, ppem, dx=0, dy=0):
    height, width = frame['image'].shape
    surface = cairo.ImageSurface(cairo.FORMAT_A8, width, height)
    context = cairo.Context(surface)
    context.set_antialias(cairo.ANTIALIAS_NONE)
    context.translate(-frame['xmin']+dx, frame['ymax']+1+dy)
    context.scale(ppem/1000, -ppem/1000)
    context.set_source_rgba(1,1,1,1)
    path.draw(CairoPen(None, context))
    context.fill()
    surface.flush()
    return np.frombuffer(surface.get_data(), dtype=np.uint8).reshape(height, surface.get_stride())[:, :width].copy()


def comparison(image, reference):
    a, b = image > 127, reference > 127
    union = np.count_nonzero(a | b)
    return {'iou': float(np.count_nonzero(a & b)/union),
            'xor_over_union': float(np.count_nonzero(a ^ b)/union),
            'ink_area_ratio': float(np.count_nonzero(a)/np.count_nonzero(b))}


def save_svg(path, filename, advance=1000):
    pen = SVGPathPen(None); path.draw(pen)
    Path(filename).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-50 -800 {advance+100:g} 1050"><path transform="scale(1,-1)" d="{pen.getCommands()}"/></svg>\n')


def trace(frame, ppem, directory, name):
    import subprocess
    image = frame['image']
    height, width = image.shape
    pbm = Path(directory)/f'{name}.pbm'
    pbm.write_bytes(f'P4\n{width} {height}\n'.encode() + np.packbits(image>127, axis=1).tobytes())
    svg = pbm.with_suffix('.svg')
    subprocess.run(['potrace', '--svg', '--turdsize', '0', '--alphamax', '1', '--opttolerance', '0.2', '--output', str(svg), str(pbm)], check=True, capture_output=True)
    path = pathops.Path()
    # FontTools' SVG reader does not propagate group transforms. Parse the
    # standard Potrace path coordinates explicitly: tenths of a pixel, y up.
    from fontTools.svgLib.path import parse_path
    root = ET.fromstring(svg.read_text())
    groups = list(root.iter('{http://www.w3.org/2000/svg}g'))
    expected = f'translate(0.000000,{height:.6f}) scale(0.100000,-0.100000)'
    if len(groups) != 1 or groups[0].get('transform') != expected:
        raise ValueError('Unexpected Potrace SVG transform')
    for element in root.iter('{http://www.w3.org/2000/svg}path'):
        parse_path(element.attrib['d'], path.getPen())
    path = path.transform(100/ppem, 0, 0, 100/ppem,
                          frame['xmin']*1000/ppem, (frame['ymax']+1-height)*1000/ppem)
    return pathops.simplify(path)


def signature(path):
    return [[op for op, points in contour.segments] for contour in path.contours]


def reconstruct_round_glyph(path, pieces_per_quadrant=8):
    """Research-only common cubic topology for the two smooth rings of o.

    Shared extremum landmarks and winding are required. This is deliberately
    not a generic topology normalizer for serif corners or other glyphs.
    """
    from fontTools.pens.basePen import BasePen
    class Flatten(BasePen):
        def __init__(self):
            super().__init__(None); self.contours=[]
        def _moveTo(self, p): self.points=[np.array(p,dtype=float)]
        def _lineTo(self, p): self.points.append(np.array(p,dtype=float))
        def _curveToOne(self, p1, p2, p3):
            p0=self._getCurrentPoint()
            for t in np.linspace(0,1,129)[1:]:
                self.points.append((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3))
        def _qCurveToOne(self,p1,p2):
            p0=self._getCurrentPoint()
            for t in np.linspace(0,1,129)[1:]:
                self.points.append((1-t)**2*np.array(p0)+2*(1-t)*t*np.array(p1)+t*t*np.array(p2))
        def _closePath(self):
            a=np.array(self.points)
            if np.linalg.norm(a[-1]-a[0])<1e-8: a=a[:-1]
            self.contours.append(a)
    pen=Flatten();path.draw(pen)
    if len(pen.contours)!=2: raise ValueError('o reconstruction requires two closed rings')
    contours=sorted(pen.contours,key=lambda a:abs(np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))),reverse=True)
    result=pathops.Path();errors=[]
    for points in contours:
        start=int(np.argmax(points[:,1]));points=np.roll(points,-start,axis=0)
        extrema=sorted({0,int(np.argmax(points[:,0])),int(np.argmin(points[:,1])),int(np.argmin(points[:,0]))})
        if len(extrema)!=4: raise ValueError('Extremum landmarks not distinct')
        boundaries=extrema+[len(points)]
        for left,right in zip(boundaries,boundaries[1:]):
            quarter=points[list(range(left,right))+[right%len(points)]]
            cumulative=np.r_[0,np.cumsum(np.linalg.norm(np.diff(quarter,axis=0),axis=1))]
            keep=np.r_[True,np.diff(cumulative)>1e-10];quarter=quarter[keep];cumulative=cumulative[keep]
            length=cumulative[-1]
            def point(s): return np.array([np.interp(s,cumulative,quarter[:,i]) for i in (0,1)])
            for index in range(pieces_per_quadrant):
                lo,hi=length*index/pieces_per_quadrant,length*(index+1)/pieces_per_quadrant
                p0,p3=point(lo),point(hi)
                eps=length*1e-4
                tangent0=point(min(length,lo+eps))-point(max(0,lo-eps))
                tangent1=point(min(length,hi+eps))-point(max(0,hi-eps))
                tangent0/=np.linalg.norm(tangent0);tangent1/=np.linalg.norm(tangent1)
                # Horizontal/vertical tangents at shared extremum landmarks.
                if index==0:
                    tangent0[1 if left in (0,boundaries[2]) else 0]=0
                    tangent0/=np.linalg.norm(tangent0)
                if index==pieces_per_quadrant-1:
                    anchor=right%len(points)
                    tangent1[1 if anchor in (0,boundaries[2]) else 0]=0
                    tangent1/=np.linalg.norm(tangent1)
                ts=np.linspace(0,1,33)
                desired=np.array([point(lo+(hi-lo)*t) for t in ts])
                b0=(1-ts)**3; b1=3*(1-ts)**2*ts; b2=3*(1-ts)*ts**2; b3=ts**3
                baseline=(b0+b1)[:,None]*p0+(b2+b3)[:,None]*p3
                matrix=np.stack((b1[:,None]*tangent0,-b2[:,None]*tangent1),axis=2).reshape(-1,2)
                lengths=np.linalg.lstsq(matrix,(desired-baseline).reshape(-1),rcond=None)[0]
                if min(lengths)<=0: raise ValueError('Negative reconstructed control handle')
                p1,p2=p0+lengths[0]*tangent0,p3-lengths[1]*tangent1
                actual=b0[:,None]*p0+b1[:,None]*p1+b2[:,None]*p2+b3[:,None]*p3
                errors.append(float(np.max(np.linalg.norm(actual-desired,axis=1))))
                if left==0 and index==0: result.moveTo(*p0)
                result.cubicTo(*p1,*p2,*p3)
        result.close()
    return result, max(errors)
