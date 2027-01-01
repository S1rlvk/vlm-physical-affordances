"""Shows the missing turn from Section 6. It needs your own copy of GAPartNet.

Run:  python3 project_boxes.py /path/to/gapartnet
The folder must hold one folder per object, such as 9288/link_annotation_gapartnet.json.
For each of our 19 objects that it finds, the script puts the 3D boxes of the parts into our
picture twice, as they are and with the turn, and compares both with our old target point.
"""
import csv, json, math, os, sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
CAMERAS = json.load(open(os.path.join(DATA, 'cameras.json')))

def pixel(point, camera):
    """Place of a 3D point in our picture of 640 by 480 pixels."""
    pose = camera['camera_pose']
    away = [point[k] - pose[k][3] for k in range(3)]
    x, y, z = (sum(pose[k][axis] * away[k] for k in range(3)) for axis in range(3))
    half = math.tan(camera['yfov'] / 2)
    return 320 + 240 * x / (-z * half), 240 - 240 * y / (-z * half)

def turned(point):
    """From the upright 3D box to the object as we drew it, tipped backwards by 90 degrees."""
    x, y, z = point
    return -y, z, -x

if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    found = 0
    for row in csv.DictReader(open(os.path.join(DATA, 'objects.csv'), newline='')):
        path = os.path.join(sys.argv[1], row['gapartnet_id'], 'link_annotation_gapartnet.json')
        if not os.path.exists(path): continue
        camera, old, parts = CAMERAS[row['gapartnet_id']], (float(row['old_point_x']), float(row['old_point_y'])), []
        for part in json.load(open(path)):
            if not part.get('is_gapart') or part.get('category') != row['part_type']: continue
            middle = [sum(corner[k] for corner in part['bbox']) / len(part['bbox']) for k in range(3)]
            as_is, right = pixel(middle, camera), pixel(turned(middle), camera)
            parts.append((math.dist(as_is, old), right, math.dist(right, old)))
        if not parts: continue
        found += 1; gap, right, apart = min(parts)
        print(f"{row['object']:18s}{row['gapartnet_id']:>7s}   without the turn {gap:6.2f} px from our old point,   with the turn ({right[0]:.0f}, {right[1]:.0f}), {apart:3.0f} px from it")
    print(f'{found} of 19 objects found')
