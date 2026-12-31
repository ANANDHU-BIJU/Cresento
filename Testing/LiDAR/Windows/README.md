# D500 LiDAR testing on a Windows laptop

We connected the D500 directly to a Windows laptop through its USB adapter. The laptop reads the scans, plots them and saves the measurements. The Raspberry Pi and the robot’s Wi-Fi network are outside this test.

## Check the USB connection

Open PowerShell in the repository root. Connect the adapter, then run these commands with Python 3 installed.

```powershell
cd .\Testing\LiDAR\Windows
python -m pip install -r requirements.txt
python -m serial.tools.list_ports -v
```

Find the adapter under **Ports (COM & LPT)** in Device Manager or in the port list. Replace `COM5` throughout this guide with its port. Close other LiDAR viewers and serial monitors before running each test.

```powershell
python d500_test.py COM5
```

The [USB test](d500_test.py) listens at 230400 baud for 10 seconds. The valid packet count should increase. If no bytes arrive, check the port, USB cable and adapter power. If bytes arrive but the valid count stays at zero, check that the sensor outputs the expected 47-byte packets. A zero distance means a missing return.

## Capture scans

Run one command at a time in the same PowerShell window. Keep the LiDAR stationary for the repeatability and change tests.

| Command | What to do | Output |
| --- | --- | --- |
| [`python d500_live.py COM5`](d500_live.py) | Scroll to zoom, hover for distance and press Space to pause. Press C to save the displayed scan. Close the plot to release the port. | One `D500_<timestamp>.csv` per save |
| [`python d500_repeat.py COM5`](d500_repeat.py) | Step clear and keep the scene still for about 25 seconds. The script saves five revolutions roughly five seconds apart. | `D500_repeat_<timestamp>.csv` |
| [`python d500_changes.py COM5`](d500_changes.py) | Follow the 45-second trial prompts. During TEST, move a box into view, hold it for three seconds and remove it. Stay clear during RECHECK. | `D500_changes_<timestamp>.csv` |

## Analyse the recordings offline

Use the paths printed by the completed tests in place of the example filenames below. The single scan saved with C has a different format and cannot replace either recording.

```powershell
$repeat = ".\D500_repeat_YYYYMMDD_HHMMSS_ffffff.csv"
python d500_grid.py $repeat
python d500_matching.py $repeat

$changes = ".\D500_changes_YYYYMMDD_HHMMSS_ffffff.csv"
python d500_replay.py $changes
```

- [Occupancy grid](d500_grid.py) combines stationary scans into 5 cm cells. Hover over a cell to inspect it, then close the plot to continue.
- [Scan matching](d500_matching.py) compares later scans with the first. It applies simulated offsets of 20 cm forward, 20 cm right and 30° clockwise in separate trials.
- [Replay](d500_replay.py) shows how the map changes at a fixed sensor position. Press Space to pause, use the arrow keys to step or press R to restart.

Grid and replay save PNG snapshots beside the input CSV. Add `--no-show` to either command to skip its interactive window. The local ignore rules keep generated room scans and snapshots out of Git by default.

## Bench results

On 31 December 2026 we recorded the following with the D500 connected to a Windows laptop.

| Test | Observation |
| --- | --- |
| Repeatability | Five revolutions contained 2,527 measurements in total. The final recorded CRC failure count was zero. |
| Stationary grid | The five scans produced a grid with 3,965 free, 164 occupied and 7,792 unknown cells. |
| Change detection | The detector flagged 136 of 198 scans during TEST. It also flagged 1 of 50 during STILL and 5 of 99 during RECHECK. |
| Replay | The 45-second recording contained 446 scans. The sensor position stayed fixed in the map. |

The change counts describe individual scans. Several scans can show the same object, and the quiet phases also produced alerts. A single horizontal scan cannot establish floor clearance. Moving-robot mapping and Raspberry Pi integration still need separate tests.
