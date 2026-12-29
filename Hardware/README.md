# Cresento circuit boards

Open a board’s `.kicad_pro` file in KiCad 10 to edit its schematic and layout with the project’s design rules. The [combined layout](PCB_Combined_Review/Cresento_Combined_Review.kicad_pcb) shows the three boards from left to right for comparison.

| Project | Function | Board size | Courtyard overlaps |
| --- | --- | ---: | ---: |
| [PCB01](PCB01_Power_Distribution/) | Power distribution | 46.85 × 66.75 mm | 1 |
| [PCB02](PCB02_Raspberry_Pi_Sensors/) | Raspberry Pi and sensor interfaces | 52.65 × 40.70 mm | 4 |
| [PCB03](PCB03_ESP32_Motor_Control/) | ESP32 and motor control | 58.80 × 52.65 mm | 12 |

## Review before fabrication

KiCad 10.0.8 reported zero unconnected items on all three boards. The overlaps above indicate where components may compete for space. Check the actual module heights, header spacing and clearance around nearby parts before ordering. On PCB03, also check the connector labels for J1, J4 and J5 against the schematic and confirm the board-only mounting hole M1.

**Use the combined file for review only.** Each board keeps its own outline and component labels. Net names carry a board prefix so signals with the same name stay separate. The gaps between boards are for viewing. This file has no fabrication rails or breakaway tabs. Regenerate the view after changing an individual layout.

The standalone view uses KiCad’s default checks, which also flag 45 plated holes inside component courtyards. The individual project settings ignore that check.

The schematics and boards contain their placed symbols and footprints. External custom libraries and the ESP32 STEP model are separate dependencies for library updates and a complete 3D view.
