<h1 align="center">Cresento</h1>

<p align="center"><strong>A compact robot for inspecting hard-to-reach spaces from a laptop.</strong></p>

<p align="center">
  <a href="#from-the-operators-seat">From the operator’s seat</a> ·
  <a href="#inside-the-project">Inside the project</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

We’re building Cresento for the moments when you need to see what’s around a corner or at the far end of a narrow passage before going in yourself.

The camera gives you a view from the robot. The microphone lets you hear what’s happening nearby, and the speaker lets you talk back. If someone is just out of frame, you can ask them a question and listen for a reply.

## From the operator’s seat

The laptop is the ground station. You steer from there while watching the live feed. The connection stays local, so you can use Cresento in a building without internet access.

```mermaid
flowchart LR
    A["Operator’s laptop"] -->|"Steering commands and voice"| B["Cresento"]
    B -->|"Live video and sound"| A
```

Both directions share the same Wi-Fi link. For the person driving, the important question is how quickly a turn of the wheels shows up on screen.

## Inside the project

Cresento brings together a Raspberry Pi, an ESP32, custom circuit boards and a mechanical assembly. We’ve organized the repository around the parts you might want to work on.

| If you’re interested in… | Start here |
| --- | --- |
| How the electronics fit together | [KiCad schematics and PCB layouts](Hardware/) |
| How the robot is built | [CAD models and assemblies](Mechanical/) |
| What runs on the ESP32 | [Firmware](Firmware/) |
| What runs on the Raspberry Pi and laptop | [Software](Software/) |
| How we evaluate the prototype | [Testing](Testing/) and [design notes](Documentation/) |

**Current status** — The [three KiCad projects and combined layout](Hardware/) are available for review. Mechanical files and software are still in development.
