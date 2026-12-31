"""Cresento D500 | Rebuild an evolving 5 cm map from a stationary d500_changes CSV.
Run python d500_replay.py <changes.csv> with a capture from d500_changes.py. Requires numpy and matplotlib. No sensor connection.
Controls: space pauses, arrow keys step, R restarts. Click the graph to seek.
The computed ICP displacement is a diagnostic only. The origin is fixed by design.
This is a mapping exercise, not a safe navigation system.
"""
import argparse
import csv
from pathlib import Path
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.ticker import MultipleLocator

CELL=.05
A=np.deg2rad(np.arange(360))
RAYS=np.column_stack((np.sin(A),np.cos(A)))


def load(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        cols=[f'mm_{j:03d}' for j in range(360)]
        if not reader.fieldnames or not set(cols+['phase','elapsed_s']).issubset(reader.fieldnames):
            raise ValueError('Choose a CSV saved by d500_changes.py.')
        rows=[row for row in reader if row['phase']!='REFERENCE']
    if len(rows)<3:
        raise ValueError('Too few scans.')
    ts=np.array([float(row['elapsed_s']) for row in rows])
    if not np.all(np.isfinite(ts)) or np.any(np.diff(ts)<=0):
        raise ValueError('Expected increasing timestamps.')
    mm=np.array([[float(row[key] or 'nan') for key in cols] for row in rows])
    mm[~((mm>0)&(mm<=12000))]=np.nan
    return ts-ts[0],mm/1000


def position_checks(dist):
    # Compare to the initial scan, without feeding each estimate into the next one.
    # Estimate only small shifts and rotations by point-to-line ICP.
    ref=RAYS*dist[0,:,None]
    left,right=np.roll(ref,2,axis=0),np.roll(ref,-2,axis=0)
    v=right-left
    length=np.linalg.norm(v,axis=1)
    normal=np.c_[-v[:,1],v[:,0]]/np.maximum(length[:,None],1.e-9)
    mask=((length>.01)&(length<.4)&(np.abs(((ref-left)*normal).sum(axis=1))<.02)
          &(np.linalg.norm(ref-left,axis=1)<.22)&(np.linalg.norm(ref-right,axis=1)<.22))
    targets,normals=ref[mask],normal[mask]
    out=np.full((len(dist),3),np.nan)
    if len(targets)<40:
        return out
    for idx,d in enumerate(dist):
        p=(RAYS*d[:,None])[np.isfinite(d)]
        offset=np.zeros(2)
        yaw=0.
        for _ in range(15):
            c,s=np.cos(yaw),np.sin(yaw)
            rot=p@np.array([[c,-s],[s,c]])
            moved=rot+offset
            sq=((moved[:,0,None]-targets[:,0])**2+(moved[:,1,None]-targets[:,1])**2)
            j=sq.argmin(axis=1)
            ok=sq[np.arange(len(j)),j]<.12**2
            if ok.sum()<max(40,len(d)*.4):
                break
            n=normals[j[ok]]
            gap=((moved[ok]-targets[j[ok]])*n).sum(axis=1)
            wt=np.sqrt(np.minimum(1.,.015/np.maximum(1e-9,np.abs(gap))))
            mat=np.c_[n,n[:,0]*rot[ok,1]-n[:,1]*rot[ok,0]]
            step,_,rank,_=np.linalg.lstsq(mat*wt[:,None],-gap*wt,rcond=None)
            if rank!=3:
                break
            offset+=step[:2]
            yaw+=step[2]
            if np.linalg.norm(step)<1.e-5:
                out[idx]=[*offset,np.rad2deg(yaw)]
                break
    return out


def build_maps(dist):
    pts=dist[:,:,None]*RAYS
    lo=np.floor(np.minimum(0,np.nanmin(pts,axis=(0,1)))/.25)*.25-.15
    hi=np.ceil(np.maximum(0,np.nanmax(pts,axis=(0,1)))/.25)*.25+.15
    nx,ny=np.rint((hi-lo)/CELL).astype(int)+1
    ix,iy=np.rint(-lo/CELL).astype(int)
    extent=np.array([lo[0]-.025,hi[0]+.025,lo[1]-.025,hi[1]+.025])
    # Precompute cells intersected by each of the 360 fixed directions.
    # Each boundary crossing is measured from the sensor centre.
    edges=(np.arange(max(nx,ny))+.5)*CELL
    times=np.sort(np.concatenate([edges[None,:]/np.maximum(abs(r[:,None]),1.e-12)
                                  for r in RAYS.T],axis=1),axis=1)
    times=np.column_stack((np.zeros(360),times[:,:2*max(nx,ny)-1]))
    times=times[:,:np.where(times.min(axis=0)<=np.nanmax(dist))[0][-1]+1]
    cellpos=(np.floor((times[:,:,None]+1.e-8)*RAYS[:,None,:]/CELL+.5)).astype(int)
    index=(cellpos[:,:,1]+iy)*nx+cellpos[:,:,0]+ix
    evidence=np.zeros(ny*nx,dtype=np.int16)
    images=np.empty((len(pts),ny,nx),dtype=np.uint8)
    for i,values in enumerate(pts):
        x,y=np.floor(values[np.isfinite(values[:,0])]/CELL+.5).astype(int).T
        hit=(y+iy)*nx+x+ix
        paths=index[times<dist[i,:,None]-1.e-9]
        # Each square receives only one vote per scan. Missing rays cast no vote.
        vote=np.zeros_like(evidence)
        vote[paths]=-1
        vote[hit]=2
        evidence=np.clip(evidence+vote,-6,6)
        # Unknown, free or occupied. A new closer hit immediately hides a free label.
        images[i]=np.where(evidence>=3,2,np.where((evidence<=-2)&(vote!=2),1,0)).reshape(ny,nx)
    return images,extent,pts


class Replay:
    def __init__(self,t,d,checks,grids,extent,pts):
        self.t,self.d,self.checks,self.grids,self.pts=t,d,checks,grids,pts
        ink='#102e43';teal='#006b70';muted='#486375';orange='#c04b1c'
        self.fig=fig=plt.figure(figsize=(12,7.2),dpi=100,facecolor='white')
        fig.canvas.manager.set_window_title('Cresento | D500 map replay')
        def label(x,y,s,size=11,c=ink,b=False):
            return fig.text(x,y,s,fontsize=size,color=c,weight='bold' if b else 'normal')
        label(.055,.941,'CRESENTO    /    D500                                     STATIONARY SENSOR',11,muted,True)
        label(.055,.865,'How a moving object changes the map',21,ink,True)
        self.clock=label(.805,.873,'',13,teal,True)
        ax=fig.add_axes([.05,.155,.38,.65])
        self.img=ax.imshow(grids[0],extent=extent,origin='lower',interpolation='nearest',
                           cmap=ListedColormap(['#cdd8df','#fffefa','#09575d']),vmin=0,vmax=2)
        ax.scatter(0,0,s=85,marker='^',c=ink,ec='white',zorder=6)
        self.beam,=ax.plot([],[],color=orange,lw=2.6,marker='o',markevery=[-1],ms=6,zorder=5)
        self.dots=ax.scatter([],[],s=5,color=orange,linewidths=0,zorder=4)
        ax.set_xlabel('Left / right (m)',color=muted)
        ax.set_ylabel('Behind / ahead (m)',color=muted)
        ax.xaxis.set_major_locator(MultipleLocator(1))
        ax.yaxis.set_major_locator(MultipleLocator(1))
        self.ax=fig.add_axes([.506,.435,.439,.253])
        label(.505,.778,'Distance along the orange line',14,ink,True)
        label(.505,.73,'114° clockwise from the front of the LiDAR',11,muted)
        a=self.ax
        a.set_xlim(0,t[-1])
        a.set_ylim(0,max(2,np.nanmax(d[:,114])*1.05) if np.isfinite(d[:,114]).any() else 2)
        a.grid(color='#e5edf0')
        a.set_xlabel('Time (seconds)',color=muted)
        a.set_ylabel('Metres',color=muted)
        self.line,=a.plot([],[],color=teal,lw=2)
        self.dot,=a.plot([],[],'o',ms=7,color=orange)
        self.cursor=a.axvline(t[0],color=orange,lw=1,alpha=.6)
        for panel in (ax,a):
            panel.tick_params(colors=muted,length=0,pad=5)
            for edge in panel.spines.values():edge.set_color('#b1c1cb')
        label(.506,.304,'CURRENT DISTANCE',10,muted,True)
        self.dist=label(.506,.245,'',19,orange,True)
        label(.732,.304,'APPARENT SHIFT',10,muted,True)
        self.shift=label(.732,.245,'',19,ink,True)
        label(.506,.175,'The sensor stayed in one spot. A small estimated shift',11,muted)
        label(.506,.144,'shows how much the scan alignment varies.',11,muted)
        label(.054,.068,'White = beam path     •     Teal = repeated hits     •     Grey = unknown     •     Orange = current scan',10,ink,True)
        self.status=label(.054,.023,'',10,muted)
        self.i=0
        self.playing=False
        self.update(0)

    def update(self,i):
        self.i=i
        self.img.set_data(self.grids[i])
        pt=self.pts[i]
        self.dots.set_offsets(pt[np.isfinite(pt[:,0])])
        x,y=pt[114]
        self.beam.set_data([0,x],[0,y])
        self.line.set_data(self.t[:i+1],self.d[:i+1,114])
        self.dot.set_data([self.t[i]],[self.d[i,114]])
        self.cursor.set_xdata([self.t[i]]*2)
        self.clock.set_text(f'{self.t[i]:04.1f} / {self.t[-1]:.1f} s')
        val=self.d[i,114]
        self.dist.set_text(f'{val:.3f} m' if np.isfinite(val) else 'No return')
        mm=np.linalg.norm(self.checks[i,:2])*1000
        self.shift.set_text(f'{mm:.1f} mm' if np.isfinite(mm) else 'Uncertain')
        self.status.set_text(f'Scan {i+1} of {len(self.t)}     |     5 cm grid     |     Laser height only')

    def play(self):
        def seek(i,run):
            self.update(max(0,min(len(self.t)-1,i)))
            self.playing=run
            self.start=time.monotonic()-self.t[self.i]
            self.status.set_text(('Playing' if run else 'Paused') + '      Space = pause / play     |     Click graph to jump     |     Left / right = step     |     R = restart')
            self.fig.canvas.draw_idle()
        def tick():
            if not self.playing:return
            i=int(np.searchsorted(self.t,time.monotonic()-self.start,side='right'))-1
            if i!=self.i:
                oldstart=self.start
                seek(i,i<len(self.t)-1)
                self.start=oldstart
        def key(ev):
            if ev.key==' ':seek(0 if self.i==len(self.t)-1 else self.i,not self.playing)
            if ev.key in ('left','right'):seek(self.i+(-1 if ev.key=='left' else 1),False)
            if ev.key=='r':seek(0,True)
        def click(ev):
            if ev.inaxes==self.ax and ev.xdata is not None:seek(int(np.argmin(abs(self.t-ev.xdata))),False)
        self.fig.canvas.mpl_connect('button_press_event',click)
        self.fig.canvas.mpl_connect('key_press_event',key)
        timer=self.fig.canvas.new_timer(interval=35)
        timer.add_callback(tick)
        seek(0,True)
        timer.start()
        plt.show()
        timer.stop()


def main():
    parser=argparse.ArgumentParser(description='Replay a D500 changes CSV offline.')
    parser.add_argument('csv',type=Path)
    parser.add_argument('--no-show',action='store_true')
    args=parser.parse_args()
    ts,d=load(args.csv)
    print(f'Building the map from {len(ts)} scans. Please wait...',flush=True)
    grids,extent,pts=build_maps(d)
    est=position_checks(d)
    shift=np.linalg.norm(est[:,:2],axis=1)*1000
    print('Scans with a position estimate:',np.isfinite(shift).sum())
    if np.isfinite(shift).any():
        print(f'Median apparent shift: {np.nanmedian(shift):.1f} mm. Largest: {np.nanmax(shift):.1f} mm.')
    replay=Replay(ts,d,est,grids,extent,pts)
    replay.update(len(ts)-1)
    out=args.csv.with_name(args.csv.stem+'_replay.png')
    replay.fig.savefig(out,dpi=160)
    print('Final snapshot:',out)
    if not args.no_show:replay.play()

if __name__=='__main__':
    try:main()
    except (OSError,ValueError) as exc:
        raise SystemExit(f'{exc}\nSupply a CSV from d500_changes.py.')
