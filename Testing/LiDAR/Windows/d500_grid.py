"""Cresento | Stationary D500 occupancy grid.

Run python d500_grid.py <repeat.csv> with a capture from d500_repeat.py.
Use --no-show for file output only. Requires numpy and matplotlib.
The origin is the LiDAR rotation centre. Positive x is right, positive y forward.
All scans must be taken at the same position and orientation.
"""
import argparse
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle
from matplotlib.ticker import MultipleLocator, FuncFormatter

CELL = 0.05  # metres per cell
UNKNOWN, FREE, OCCUPIED = -1, 0, 100
INK, MUTED, ORANGE = '#102e43', '#435f73', '#cc4814'
COLORS = ['#cbd6df', '#fffefa', '#0b5559']


def load_scans(path):
    rows = np.genfromtxt(path, delimiter=',', names=True, encoding='utf-8-sig', ndmin=1)
    cols = {'scan','angle_deg','distance_mm'}
    if not cols.issubset(rows.dtype.names or ()):
        raise ValueError('Please use a multi-scan CSV created by d500_repeat.py.')
    result = []
    for num in np.unique(rows['scan']):
        scan = rows[rows['scan']==num]
        valid = (np.isfinite(scan['distance_mm']) & (scan['distance_mm']>0)
                 & (scan['distance_mm']<=12000) & np.isfinite(scan['angle_deg']))
        if not valid.any():
            raise ValueError(f'Scan {num:g} has no usable measurements.')
        angle = np.deg2rad(scan['angle_deg'][valid])
        dist = scan['distance_mm'][valid]/1000
        result.append(dist[:,None]*np.column_stack((np.sin(angle),np.cos(angle))))
    if len(result)<2:
        raise ValueError('At least two stationary scans are required.')
    return result


def trace(x, y):
    """Walk along a laser beam in coordinates measured in cells.
    Cell (0,0) is centred at the sensor. Diagonal corner crossings
    skip cells touched at just one point. Exclude the hit cell.
    """
    ex, ey = int(np.floor(x+.5)), int(np.floor(y+.5))
    sx, sy = (1 if x>0 else -1), (1 if y>0 else -1)
    dx = 1/abs(x) if ex else np.inf
    dy = 1/abs(y) if ey else np.inf
    tx, ty = .5*dx, .5*dy
    i = j = 0
    while (i,j)!=(ex,ey):
        yield i,j
        if i==ex or (j!=ey and ty<tx-1e-12):
            j += sy
            ty += dy
        elif j==ey or tx<ty-1e-12:
            i += sx
            tx += dx
        else:
            i += sx
            j += sy
            tx += dx
            ty += dy


def build(scans):
    # Count each scan only once per cell. A hit wins over a crossing within a scan.
    bounds = np.vstack(scans+[np.zeros((1,2))])
    low = np.floor(bounds.min(axis=0)*2)/2 - .25
    high = np.ceil(bounds.max(axis=0)*2)/2 + .25
    ix,iy = np.rint(-low/CELL).astype(int)
    nx,ny = np.rint((high-low)/CELL).astype(int)+1
    hits = np.zeros((ny,nx),dtype=int)
    clear = np.zeros_like(hits)
    for pts in scans:
        h = np.zeros_like(hits,dtype=bool)
        f = np.zeros_like(h)
        for x,y in pts/CELL:
            ex,ey = int(np.floor(x+.5)), int(np.floor(y+.5))
            h[ey+iy,ex+ix]=True
            for a,b in trace(x,y):
                f[b+iy,a+ix]=True
        hits += h
        clear += f & ~h
    # A strict majority is required. A single conflicting hit blocks a free label.
    majority = len(scans)//2+1
    grid = np.full_like(hits,UNKNOWN)
    grid[(hits==0)&(clear>=majority)]=FREE
    grid[hits>=majority]=OCCUPIED
    return grid, hits, clear, ix, iy


def draw(result, scans):
    grid,hits,clear,ix,iy = result
    ny,nx=grid.shape
    extent = np.array([-.5-ix, nx-.5-ix, -.5-iy, ny-.5-iy])*CELL
    colors = np.where(grid==UNKNOWN,0,np.where(grid==FREE,1,2))
    fig = plt.figure(figsize=(12,8.4),facecolor='white')
    fig.canvas.manager.set_window_title('Cresento | Stationary D500 grid')
    def text(x,y,label,size=11,color=INK,bold=False):
        fig.text(x,y,label,fontsize=size,color=color,weight='bold' if bold else 'normal')
    text(.05,.947,'CRESENTO    /    D500 LiDAR',11,MUTED,True)
    text(.05,.881,'What the LiDAR could see from one spot',23,INK,True)
    text(.05,.837,f'{len(scans)} stationary scans    /    {sum(map(len,scans)):,} distance readings    /    Each square covers 5 cm × 5 cm',12,MUTED)
    text(.05,.775,'Full view',14,INK,True)
    text(.543,.775,'Close-up around the sensor',14,INK,True)
    ax=fig.add_axes([.078,.142,.385,.60])
    zoom=fig.add_axes([.543,.386,.405,.356])
    def readout(x,y):
        col,row=int(np.floor(x/CELL+.5))+ix,int(np.floor(y/CELL+.5))+iy
        if 0<=row<ny and 0<=col<nx:
            name={UNKNOWN:'Unknown',FREE:'Free',OCCUPIED:'Occupied'}[grid[row,col]]
            return f'{name}   x={x:.2f} m  y={y:.2f} m   hit: {hits[row,col]}   clear: {clear[row,col]}'
        return ''
    for panel in (ax,zoom):
        panel.imshow(colors,cmap=ListedColormap(COLORS),origin='lower',extent=extent,
                     vmin=0,vmax=2,interpolation='nearest')
        panel.scatter(0,0,marker='^',s=155 if panel==zoom else 75,c=ORANGE,
                      linewidths=1,edgecolors='white',zorder=6)
        panel.set_facecolor(COLORS[0])
        panel.tick_params(colors=MUTED,length=0,labelsize=9,pad=5)
        for side in panel.spines.values():
            side.set_color('#a3b4c1')
        panel.format_coord=readout
    ax.set_xlabel('Left / right (m)',color=MUTED,fontsize=10)
    ax.set_ylabel('Behind / ahead (m)',color=MUTED,fontsize=10)
    ax.xaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(1))
    # The close-up always includes the origin, even in very small rooms.
    x1,x2,y1,y2 = -.475,1.025,-.375,.825
    zoom.set(xlim=(x1,x2),ylim=(y1,y2))
    for v in np.arange(x1,x2+.001,CELL):
        zoom.axvline(v,c='#96aab8',lw=.4,alpha=.6)
    for v in np.arange(y1,y2+.001,CELL):
        zoom.axhline(v,c='#96aab8',lw=.4,alpha=.6)
    for axis in (zoom.xaxis,zoom.yaxis):
        axis.set_major_locator(MultipleLocator(.25))
        axis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}'))
    zoom.set_xlabel('Metres from the sensor',color=MUTED,fontsize=10)
    ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,lw=1.2,ls='--',ec=ORANGE))
    ahead = np.flatnonzero(grid[iy:,ix]==OCCUPIED)
    if len(ahead) and .28 <= ahead[0]*CELL < y2:
        height = ahead[0]*CELL
        zoom.annotate('',xy=(0,height),xytext=(0,.04),
                      arrowprops=dict(arrowstyle='->',color=ORANGE,lw=1.6))
        zoom.text(.045,height/2,f'{height*100:.0f} cm ahead',color=ORANGE,
                  va='center',fontsize=11,weight='bold')
    else:
        zoom.text(.05,.08,'Front ↑',color=ORANGE,fontsize=10,weight='bold')
    for j,(label,fill,explain) in enumerate([
        ('Free',COLORS[1],'The laser passed through this square.'),
        ('Occupied',COLORS[2],'The laser hit a surface here.'),
        ('Unknown',COLORS[0],'Too few readings or conflicting evidence.')]):
        y=.278-j*.049
        fig.add_artist(Rectangle((.545,y-.005),.02,.027,transform=fig.transFigure,
                                 fc=fill,ec='#9aabb6',lw=.8))
        text(.58,y,label,11,INK,True)
        text(.665,y,explain,10,MUTED)
    text(.544,.128,'▲   LiDAR position       - - -   Close-up boundary',10,ORANGE,True)
    text(.05,.045,'The map shows one horizontal slice at laser height. It cannot confirm floor clearance or a safe route.',11,MUTED)
    return fig


def main():
    ap=argparse.ArgumentParser(description='Build an offline grid from stationary D500 scans.')
    ap.add_argument('csv',type=Path)
    ap.add_argument('--no-show',action='store_true')
    args=ap.parse_args()
    scans=load_scans(args.csv)
    result=build(scans)
    grid,hits,clear,ix,iy=result
    fig=draw(result,scans)
    dest=args.csv.with_name(args.csv.stem+'_grid.png')
    fig.savefig(dest,dpi=175)
    print(f'{len(scans)} scans. Grid cell size: 5 cm. Sensor at (0, 0).')
    for code,name in [(FREE,'Free'),(OCCUPIED,'Occupied'),(UNKNOWN,'Unknown')]:
        print(f'{name}: {np.count_nonzero(grid==code)} cells')
    print('Map saved to',dest.resolve())
    if not args.no_show:
        print('Hover over the map to inspect a square. Close the window to finish.')
        plt.show()

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError) as err:
        raise SystemExit(f'{err}\nSupply a CSV from d500_repeat.py.')
