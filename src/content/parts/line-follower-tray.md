---
title: Line follower tray
summary: A one-unit-high LEGO tray that the HiWonder 8-channel line follower snaps into.
group: cameras
order: 40
status: draft
facts:
- label: Holds
  value: HiWonder 8-channel line follower
- label: Prints
  value: 1, underside down, no supports
- label: Height
  value: One LEGO unit
- label: Mounts with
  value: 7 LEGO Technic pin holes
hardware:
- LEGO pins to attach it
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/hwline_case.scad
pieces:
- id: tray
  label: Tray
  note: 7-hole LEGO bar, two fixed lips, two clips between the LEDs, a window for each sensor
- id: pcb
  label: Line follower board
  note: Our model of the board
  bought: true
- id: sensors
  label: Sensors
  note: Eight, looking down 1.7 mm below the tray
  bought: true
- id: sockets
  label: Sockets
  note: Open backward beside the tab
  bought: true
- id: leds
  label: LEDs
  note: Along the front edge and by the button
  bought: true
- id: button
  label: Button
  bought: true
- id: top
  label: Socket pins and chips
  bought: true
prints:
- title: Tray
  note: Print 1
---


This is a first draft. It hasn't been printed and tried on the board yet.

## How it works

The board drops in from above with its LEDs up, and its sensors look down through windows in the floor, 1.7 mm below the tray. The two back corners of its tab go under two fixed lips. Then the front edge presses down past two clips on the front wall. The clips stand in the two places along the front edge where there is no LED, so all the LEDs stay in view.

The front wall is cut free of the floor on each side of a clip, so it can bend out as the board goes in and spring back over it.

Behind the tab is a bar of seven LEGO pin holes. They alternate up-and-down and front-to-back, and the centre one is front-to-back. The tray is meant to go on the front of a robot.

## Printing

Print one, underside down, the way the file is turned. It needs no supports.

## Putting it together

1. Tilt the board up at the front and slide the back corners of its tab under the two lips.
2. Press the front edge down until it snaps past the two clips.
3. Pin the tray to the front of your robot through the bar.
