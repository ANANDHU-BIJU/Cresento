"""Cresento D500 | Stationary change test | python d500_changes.py COM5
Requires pyserial, numpy and matplotlib. No commands are sent to the sensor.
The detector compares a scan with a fixed reference. It does not classify objects,
estimate velocity, or provide a safety function. Never use it to decide a path is safe.
CSV arrays use integer directions 0..359 clockwise. Empty cells indicate no return.
The LDS19 packet decoder follows the LD19 development manual, section 3.
"""
import csv
import warnings
import sys
import math
import threading
import time
import struct
from queue import Queue, Empty, Full
from datetime import datetime
from pathlib import Path

try:
    import serial
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
except ImportError as exc:
    sys.exit(f"{exc}\nRun: python -m pip install pyserial numpy matplotlib")


def crc8(data):
    c = 0
    for byte in data:
        c ^= byte
        for _ in range(8):
            c = ((c << 1) ^ (0x4D if c & 128 else 0)) & 255
    return c


class Receiver:
    def __init__(self):
        self.buffer = bytearray()
        self.points = []
        self.previous = None
        self.synced = False
        self.errors = 0
        self.frames = Queue(maxsize=25)
        self.stop = threading.Event()
        self.problem = ""

    def feed(self, data):
        self.buffer.extend(data)
        while True:
            i = self.buffer.find(b'\x54\x2c')
            if i < 0:
                self.buffer[:] = self.buffer[-1:] if self.buffer.endswith(b'\x54') else b''
                return
            del self.buffer[:i]
            if len(self.buffer) < 47:
                return
            p = self.buffer[:47]
            if crc8(p[:-1]) != p[-1]:
                self.errors += 1
                del self.buffer[:1]
                continue
            del self.buffer[:47]
            speed, start = struct.unpack_from('<HH', p, 2)
            end = struct.unpack_from('<H', p, 42)[0]
            step = ((end-start) % 36000) / 11
            for j, (mm, quality) in enumerate(struct.iter_unpack('<HB', p[6:42])):
                angle = ((start + step*j) % 36000) / 100
                if self.previous is not None and self.previous - angle > 180:
                    if self.synced and self.points:
                        try:
                            self.frames.put_nowait((time.monotonic(), self.points, speed/360, self.errors))
                        except Full:
                            raise RuntimeError("Processing fell behind. Close other applications and retry.")
                    self.synced = True
                    self.points = []
                self.previous = angle
                if len(self.points) < 4000:
                    self.points.append((angle, mm, quality))

    def run(self, port):
        try:
            while not self.stop.is_set():
                self.feed(port.read(256))
        except (OSError, RuntimeError, serial.SerialException) as exc:
            self.problem = f"Connection lost: {exc}"
            print(self.problem)


DEG = np.arange(360)
RAYS = np.stack((np.sin(np.deg2rad(DEG)), np.cos(np.deg2rad(DEG))), axis=1)
PHASES = [(5, "PREPARE", "Step out of the test area. Keep the sensor still."),
          (10, "LEARN", "Stay clear while the sensor learns the room."),
          (15, "STILL", "Keep everything still. Watch for false alerts."),
          (35, "TEST", "Move a box into view, hold for 3 seconds, then remove it."),
          (45, "RECHECK", "Stay out of the test area for the final check.")]


def sample(points):
    # Closest measured ray per degree. Do not interpolate across an object edge.
    a, d, _ = np.asarray(points).T
    order = a.argsort()
    a, d = a[order], d[order]
    a = np.r_[a[-1]-360, a, a[0]+360]
    d = np.r_[d[-1], d, d[0]]
    j = np.searchsorted(a, DEG)
    i = np.where(abs(a[j]-DEG) < abs(a[j-1]-DEG), j, j-1)
    return np.where((abs(a[i]-DEG) <= .8) & (d[i] > 0), d[i], np.nan)


def groups(mask):
    # Require a run of three or more adjacent directions, including across zero.
    middle = mask & np.roll(mask, 1) & np.roll(mask, -1)
    return np.roll(middle, 1) | middle | np.roll(middle, -1)


class Changes:
    def __init__(self):
        self.history = []
        self.ref = np.full(360, np.nan)
        self.previous = np.zeros(360, dtype=int)
        self.ready = False

    def learn(self, values):
        self.history.append(values.copy())

    def finish(self):
        if len(self.history) < 20:
            raise RuntimeError("Too few learning scans. Check the USB connection.")
        h = np.array(self.history)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            low, med, high = np.nanpercentile(h, [10,50,90], axis=0)
        # Starting settings for this bench test, not manufacturer limits.
        stable = (np.mean(np.isfinite(h), axis=0) >= .8) & (high-low <= 150)
        self.ref = np.where(stable, med, np.nan)
        if not stable.any():
            raise RuntimeError("No stable reference. Keep sensor and room still and try again.")
        self.ready = True

    def detect(self, values):
        delta = self.ref - values
        # Closer: +1. Farther: -1. Missing or unstable directions never trigger.
        state = groups(delta >= 150).astype(int) - groups(delta <= -150).astype(int)
        confirmed = np.where(state == self.previous, state, 0)
        self.previous = state
        return confirmed


def fmt(v):
    return '' if np.isnan(v) else f'{v:g}'


class Trial:
    def __init__(self, file):
        self.writer = csv.writer(file)
        self.writer.writerow(['elapsed_s','phase','motor_hz','crc_total','near_degrees',
                              'far_degrees','nearest_change_mm','nearest_angle_deg'] +
                             [f'mm_{i:03d}' for i in DEG])
        self.model = Changes()
        self.start = self.last = None
        self.stats = {phase:[0,0] for _,phase,_ in PHASES[2:]}
        self.done = False
        self.view = None

    def add(self, now, pts, hz, errors):
        if self.done:
            return
        if self.start is None:
            self.start = now
        if self.last is not None and now-self.last > .35:
            self.model.previous.fill(0)
        self.last = now
        sec = now-self.start
        if sec >= PHASES[-1][0]:
            self.done = True
            return
        end, phase, hint = next(p for p in PHASES if sec < p[0])
        values = sample(pts)
        flags = np.zeros(360, dtype=int)
        if phase == 'LEARN':
            self.model.learn(values)
        elif phase in self.stats:
            if not self.model.ready:
                self.model.finish()
                self.writer.writerow(['','REFERENCE','','','','','',''] + list(map(fmt, self.model.ref)))
            flags = self.model.detect(values)
            self.stats[phase][0] += 1
            self.stats[phase][1] += int(np.any(flags))
        near, far = np.sum(flags==1), np.sum(flags==-1)
        j = int(np.argmin(np.where(flags==1,values,np.inf))) if near else None
        self.writer.writerow([f'{sec:.3f}',phase,f'{hz:.2f}',errors,near,far,
                              int(values[j]) if near else '',j if near else ''] + list(map(fmt,values)))
        self.view = (phase, math.ceil(end-sec), hint, values, flags, j, errors)


class Display:
    def __init__(self, trial, name):
        self.trial = trial
        self.bg, self.text = '#0b1924', '#ecf3f7'
        self.fig = plt.figure(figsize=(8,7.5),facecolor=self.bg)
        self.fig.canvas.manager.set_window_title('Cresento | D500 change test')
        self.ax = self.fig.add_axes([.04,.17,.92,.59],aspect='equal',facecolor=self.bg)
        self.ax.set_axis_off()
        def label(y, value, size, color, **kw):
            return self.fig.text(.5,y,value,ha='center',va='center',fontsize=size,color=color,**kw)
        label(.949,'CRESENTO     /     D500                                      '+name,11,'#98b9ce')
        self.stage = label(.885,'Waiting for scans',19,self.text,weight='bold')
        self.hint = label(.826,'Keep the LiDAR stationary.',11,self.text)
        self.info = label(.118,'',11,self.text)
        label(.053,'Scroll to zoom     |     The test saves one CSV automatically',10,'#98b9ce')
        self.layers = []
        for col, size, desc in [('#638197',12,'Reference'),('#d2e4ef',10,'Current'),
                                ('#ff9f44',40,'Closer'),('#49e0c9',40,'Farther')]:
            self.layers.append(self.ax.scatter([],[],s=size,c=col,linewidths=0,label=desc,zorder=3+len(self.layers)))
        self.fig.legend(handles=self.layers,loc='center',bbox_to_anchor=(.5,.783),frameon=False,
                        labelcolor='linecolor',ncol=4,fontsize=10,columnspacing=1.2,handletextpad=.2)
        self.ax.plot(0,0,'^',color='white',ms=8,zorder=7)
        self.rings = []
        self.level = 4
        self.zoom()
        self.fig.canvas.mpl_connect('scroll_event',self.zoom)

    def zoom(self, event=None):
        if event is not None:
            self.level = max(0,min(5,self.level + (-1 if event.step>0 else 1)))
        r = [1,2,3,4,6,12][self.level]
        for item in self.rings:
            item.remove()
        self.rings.clear()
        self.ax.set(xlim=(-1.2*r,1.2*r),ylim=(-1.14*r,1.14*r))
        for rad in (r/4,r/2,3*r/4,r):
            self.rings.append(self.ax.add_patch(Circle((0,0),rad,fill=False,color='#294455')))
            self.rings.append(self.ax.text(.707*rad,.707*rad,f'{rad:g} m',color='#adcad9',ha='center',fontsize=9))
        for i, name in zip([0,90,180,270],['Front','Right','Back','Left']):
            x,y = RAYS[i]*r
            self.rings.extend(self.ax.plot([0,x],[0,y],lw=.8,color='#294455'))
            self.rings.append(self.ax.text(1.09*x,1.09*y,name,color='#adcad9',ha='center',va='center',fontsize=10))
        self.fig.canvas.draw_idle()

    def update(self):
        phase, seconds, hint, values, flags, j, crc = self.trial.view
        self.stage.set_text(f'{phase}     {seconds} s')
        self.hint.set_text(hint)
        for layer, ranges in zip(self.layers, (self.trial.model.ref,values,
                                  np.where(flags==1,values,np.nan),np.where(flags==-1,values,np.nan))):
            xy = RAYS * ranges[:,None]/1000
            layer.set_offsets(xy[np.isfinite(ranges)])
        if not np.isfinite(values).any():
            msg = "No distance readings"
        elif j is not None:
            msg = f'Closest new return at {values[j]/1000:.2f} m, {j}°'
        elif np.any(flags==-1):
            msg = 'A farther surface is now visible'
        else:
            msg = 'No confirmed change' if self.trial.model.ready else 'Setting up'
        self.info.set_text(f'{msg}      |      CRC errors {crc}')
        self.fig.canvas.draw_idle()


def main():
    name = sys.argv[1] if len(sys.argv)>1 else 'COM5'
    path = Path.cwd()/datetime.now().strftime('D500_changes_%Y%m%d_%H%M%S_%f.csv')
    r = Receiver()
    with serial.Serial(name,230400,timeout=.1) as port, path.open('x',newline='',encoding='utf8') as out:
        trial = Trial(out)
        ui = Display(trial,name)
        plt.show(block=False)
        plt.pause(.15)
        port.reset_input_buffer()
        thread = threading.Thread(target=r.run,args=(port,),daemon=True)
        thread.start()
        print("Keep the LiDAR still. Follow the prompts in the window.",flush=True)
        last_seen = time.monotonic()
        previous = None
        try:
            while not trial.done:
                if not plt.fignum_exists(ui.fig.number):
                    raise RuntimeError("Closed before completion. Rerun for a full test.")
                if r.problem:
                    raise RuntimeError(r.problem)
                redraw = False
                for _ in range(25):
                    try:
                        frame = r.frames.get_nowait()
                    except Empty:
                        break
                    last_seen = time.monotonic()
                    trial.add(*frame)
                    if trial.done:
                        break
                    if trial.view[0] != previous:
                        previous = trial.view[0]
                        print(previous,trial.view[2],flush=True)
                        out.flush()
                    redraw = True
                if time.monotonic()-last_seen > 3:
                    raise RuntimeError("No complete scans. Check the port and cable.")
                if redraw:
                    ui.update()
                plt.pause(.025)
        finally:
            r.stop.set()
            thread.join(timeout=1)
            plt.close(ui.fig)
    print("Finished. Scans with a confirmed change:")
    for phase,(total,hit) in trial.stats.items():
        print(f"  {phase}: {hit} of {total}")
    print("Saved",path)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError,OSError,serial.SerialException) as exc:
        sys.exit(f"Test incomplete. {exc}\nClose other COM port viewers and check the connection.")
    except KeyboardInterrupt:
        sys.exit("Test stopped before completion.")
