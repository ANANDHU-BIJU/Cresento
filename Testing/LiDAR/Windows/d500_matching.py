"""Cresento D500 offline scan matching. Requires NumPy only.
Run python d500_matching.py <repeat.csv> with a capture from d500_repeat.py.
Positive X = right, positive Y = forward, positive angle = clockwise.
"""
from pathlib import Path
import argparse
import sys
import numpy as np

CASES = [('Stationary', 0,0,0), ('Forward',0,20,0),
         ('Right',20,0,0), ('Clockwise',0,0,30)]


def load_scans(filename):
    raw = np.loadtxt(filename, delimiter=',', skiprows=1, ndmin=2)
    if raw.shape[1] != 6 or len(np.unique(raw[:,0])) < 2:
        raise ValueError("Use the original multi-scan CSV made by d500_repeat.py.")
    result = []
    for i in np.unique(raw[:,0]):
        rays = raw[(raw[:,0] == i) & (raw[:,3] > 0)]
        angle = np.deg2rad(rays[:,2])
        radius = rays[:,3] / 1000
        result.append(np.column_stack((np.sin(angle),np.cos(angle))) * radius[:,None])
    return result


def rotation(theta):
    c,s = np.cos(theta),np.sin(theta)
    return np.array([[c,s],[-s,c]])


def simulate(points, right_cm, forward_cm, clockwise_deg):
    # Change the coordinate frame only. We keep the original visible surfaces.
    offset = np.array([right_cm, forward_cm]) / 100
    return (points - offset) @ rotation(np.deg2rad(clockwise_deg))


def reference_lines(points):
    # Estimate short local lines, avoiding large jumps at edges and missing rays.
    left = np.roll(points,2,axis=0)
    right = np.roll(points,-2,axis=0)
    tangent = right - left
    length = np.linalg.norm(tangent,axis=1)
    normal = np.column_stack((-tangent[:,1],tangent[:,0])) / np.maximum(length[:,None],1e-8)
    bend = np.abs(np.sum((points-left)*normal,axis=1))
    valid = ((length>.01) & (length<.40) & (bend<.02)
             & (np.linalg.norm(points-left,axis=1)<.22)
             & (np.linalg.norm(points-right,axis=1)<.22))
    return points[valid],normal[valid]


def match(reference, moving):
    """Point-to-line ICP. Every run begins with zero estimated motion."""
    targets, normals = reference_lines(reference)
    if len(targets)<30:
        raise ValueError('Too few local lines for matching.')
    angle = 0.
    shift = np.zeros(2)
    for iteration in range(60):
        turned = moving @ rotation(angle).T
        p = turned + shift
        # Closest reference point to each current point.
        dist2 = ((p[:,0,None]-targets[None,:,0])**2
                 + (p[:,1,None]-targets[None,:,1])**2)
        j = np.argmin(dist2,axis=1)
        n = normals[j]
        gap = np.sum(n*(p-targets[j]),axis=1)
        # Reject distant correspondences. Lower the weight of large errors.
        ok = dist2[np.arange(len(p)),j] < .45**2
        if ok.sum()<30:
            raise ValueError('Insufficient overlap.')
        weights = np.sqrt(np.minimum(1.,.035/np.maximum(abs(gap[ok]),1e-8)))
        derivative = n[:,0]*turned[:,1] - n[:,1]*turned[:,0]
        system = np.column_stack((n,derivative))[ok]
        step,_,rank,_ = np.linalg.lstsq(system*weights[:,None],-gap[ok]*weights,rcond=None)
        if rank<3:
            raise ValueError('Shape cannot constrain all three motions.')
        shift += step[:2]
        angle += step[2]
        if np.linalg.norm(step) < 1e-6:
            break
    return np.array([shift[0]*100,shift[1]*100,np.rad2deg(angle)])


def run(scans):
    print('Offline test using the first scan as reference.')
    print('Motion is simulated. Each new match starts from zero.')
    print('Case         Scan   Right (cm)   Forward (cm)   Clockwise (deg)')
    for name,x,y,a in CASES:
        for i,points in enumerate(scans[1:],2):
            shifted = simulate(points,x,y,a)
            dx,dy,yaw = match(scans[0],shifted)
            print(f'{name:12} {i:4} {dx:11.2f} {dy:14.2f} {yaw:17.2f}')
        print()
    print('Rotation can fail when different walls look alike. These results do not validate real motion.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    filename = parser.parse_args().csv
    try:
        run(load_scans(filename))
    except (ValueError,OSError) as exc:
        sys.exit(f'{exc}\nSupply a CSV from d500_repeat.py.')
