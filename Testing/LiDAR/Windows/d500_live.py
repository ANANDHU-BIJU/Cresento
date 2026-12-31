"""Cresento | Windows D500 live scan. Run python d500_live.py COM5
Requires pyserial, numpy, matplotlib. Reads without sending commands.
Uses the LDS19 packet format documented in LD19 Development Manual section 3.
"""
import sys
import math
import threading
import time
import struct
from queue import Queue, Empty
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
        self.frames = Queue(maxsize=1)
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
                        if self.frames.full():
                            try:
                                self.frames.get_nowait()
                            except Empty:
                                pass
                        self.frames.put_nowait((time.monotonic(), self.points, speed/360, self.errors))
                    self.synced = True
                    self.points = []
                self.previous = angle
                if len(self.points) < 4000:
                    self.points.append((angle, mm, quality))

    def run(self, port):
        try:
            while not self.stop.is_set():
                self.feed(port.read(256))
        except (OSError, serial.SerialException) as exc:
            self.problem = f"Connection lost: {exc}"
            print(self.problem)


def draw(receiver, port_name):
    bg, grid, cyan, white = '#091721', '#274351', '#5ee6cc', '#e1eef3'
    fig = plt.figure(figsize=(8.2, 7.3), facecolor=bg)
    fig.canvas.manager.set_window_title('Cresento | D500')
    ax = fig.add_axes([.045,.135,.91,.71], facecolor=bg, aspect='equal')
    ax.set_axis_off()
    fig.text(.05,.943,'CRESENTO    /    D500', color=white, weight='bold', size=14)
    fig.text(.95,.943,port_name+'    230400', color=cyan, ha='right', size=11)
    status = fig.text(.5,.89,'Waiting for scans...',color=white,ha='center', size=11)
    info = fig.text(.5,.083,'Move the cursor over a point to read its distance.',
                    color=cyan,ha='center',size=10)
    fig.text(.5,.035,'Scroll to zoom     |     Space to pause or resume     |     C to save CSV',
             color='#a4bdc9',ha='center',size=10)
    dots, = ax.plot([], [], linestyle='', marker='.', markersize=4.5, color=cyan,zorder=4)
    ax.plot(0,0,marker='^',ms=8,color='#ffbc64',zorder=5)
    rings = []
    radii = [.5,1,2,3,5,8,12]
    level = 3
    paused = False
    frame = None
    xy = np.empty((0,2))
    nonzero = None

    def rescale():
        for artist in rings:
            artist.remove()
        rings.clear()
        r = radii[level]
        ax.set(xlim=(-1.15*r,1.15*r),ylim=(-1.13*r,1.13*r))
        for a in range(0,360,45):
            x,y = math.sin(math.radians(a)), math.cos(math.radians(a))
            rings.extend(ax.plot([0,r*x],[0,r*y],lw=.7,color=grid))
            rings.append(ax.text(1.075*r*x,1.075*r*y,f'{a}°',ha='center',va='center',
                                 fontsize=9,color='#a4bdc9'))
        for d in (r/3,2*r/3,r):
            rings.append(ax.add_patch(Circle((0,0),d,fill=False,lw=.9,color=grid)))
            rings.append(ax.text(.385*d,.923*d,f'{d:.2g} m',color='#a4bdc9',fontsize=9,
                                 ha='center',va='center',backgroundcolor=bg))
        fig.canvas.draw_idle()

    def scroll(event):
        nonlocal level
        level = max(0,min(len(radii)-1,level + (-1 if event.step > 0 else 1)))
        rescale()

    def key(event):
        nonlocal paused
        if event.key == ' ' and frame is not None:
            paused = not paused
        if event.key == 'c' and frame is not None:
            path = Path.cwd()/datetime.now().strftime('D500_%Y%m%d_%H%M%S_%f.csv')
            try:
                np.savetxt(path, frame[1], delimiter=',', header='angle_deg,distance_mm,confidence',
                           comments='', fmt=['%.4f','%d','%d'])
                info.set_text('Saved '+path.name)
                print('Saved',path)
            except OSError as exc:
                info.set_text('CSV save failed. See terminal.')
                print(exc)

    def hover(event):
        if event.inaxes != ax or not len(xy):
            return
        ds = np.linalg.norm(xy - (event.xdata,event.ydata), axis=1)
        idx = ds.argmin()
        if ds[idx] < .05*radii[level]:
            a,mm,q = nonzero[idx]
            info.set_text(f'{a:.1f}°     /     {mm:.0f} mm     /     Confidence {q:.0f}')
        else:
            info.set_text('Move the cursor over a point to read its distance.')
        fig.canvas.draw_idle()

    def update():
        nonlocal frame, xy, nonzero
        if not paused:
            try:
                frame = receiver.frames.get_nowait()
            except Empty:
                pass
            else:
                data = np.array(frame[1])
                nonzero = data[data[:,1]>0]
                a = np.radians(nonzero[:,0])
                xy = np.column_stack((np.sin(a),np.cos(a))) * nonzero[:,1:2]/1000
                dots.set_data(xy[:,0],xy[:,1])
        if receiver.problem:
            status.set_text('Connection lost. Close the plot and check the terminal.')
        elif frame:
            stamp, pts, hz, errors = frame
            mode = 'PAUSED' if paused else ('STALE' if time.monotonic()-stamp>1 else 'LIVE')
            status.set_text(f'{mode}    |    Motor {hz:.2f} Hz    |    Returns {len(xy)}/{len(pts)}    |    CRC errors {errors}')
        else:
            status.set_text(f'Waiting for scans...    CRC errors {receiver.errors}')
        fig.canvas.draw_idle()

    rescale()
    for name, fn in [('scroll_event',scroll), ('motion_notify_event',hover), ('key_press_event',key)]:
        fig.canvas.mpl_connect(name,fn)
    timer = fig.canvas.new_timer(interval=80)
    timer.add_callback(update)
    timer.start()
    plt.show()
    timer.stop()


def main():
    name = sys.argv[1] if len(sys.argv)>1 else 'COM5'
    receiver = Receiver()
    try:
        with serial.Serial(name,230400,timeout=.1) as port:
            port.reset_input_buffer()
            worker = threading.Thread(target=receiver.run,args=(port,),daemon=True)
            worker.start()
            try:
                draw(receiver,name)
            finally:
                receiver.stop.set()
                worker.join(timeout=1)
    except (OSError, serial.SerialException) as exc:
        sys.exit(f'{exc}\nClose other serial viewers and check the COM port in Device Manager.')


if __name__ == '__main__':
    main()
