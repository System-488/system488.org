---
title: Nezha brick cage
summary: A cage around the Nezha breakout board, so it can be mounted any way up. Four flat prints and 11 friction pins.
kits: [nezha]
group: robots
order: 20
status: draft
facts:
- label: Fits
  value: ELECFREAKS Nezha Breakout Board V2, with its micro:bit
- label: Size
  value: 11 × 11 units, 6 high
- label: Prints
  value: '4: two sides and two end bars'
- label: Mounts with
  value: Friction pins
hardware:
- 11 friction pins, 2 units long
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/brick_frame.scad
pieces:
- id: side_j
  label: J side
  note: Bottom rail, top rail and two corner posts
- id: side_iic
  label: IIC side
  note: The J side's mirror image
- id: bar_bottom
  label: Bottom end bar
  note: Pins into the board's end holes
- id: bar_top
  label: Top end bar
  note: The same print as the bottom one
- id: pins
  label: Friction pins
  note: 11, 2 units long
  bought: true
- id: brick
  label: Nezha breakout board
  note: Our measured stand-in, with the micro:bit
  bought: true
prints:
- title: J side
  set: Cage
  note: Print 1
- title: IIC side
  set: Cage
  note: Print 1
- title: End bar
  set: Cage
  note: Print 2
- title: All four pieces
  set: One bed
  note: Both sides and both end bars on one bed, 122 × 114 mm
---


## How it works

The cage is the edges of a box around the Nezha brick: a ring at the bottom, a ring at the top, and a post up each corner. Every edge is full of pin holes, so you can turn the brick any way up and attach it from any side. One idea is to stand it on its motor end at the front of a robot, with the display and switch facing forward.

There is a 6.2 mm gap between the brick and the cage on every side for the cables. A pad crosses the gap at each of the brick's four side pin holes, and that is where the cage pins to the brick. The brick has an arch in front of each of those holes, and each pad has a matching rounded tab that fits into it.

The top ring sits 4.1 mm above the highest point of the brick, so a plate laid across the top clears the button. The micro:bit end has no bars, so the micro:bit can still slide out.

This is a first draft. Check the fit on your own brick before you build on it.

## Printing

Each piece prints flat on its outer face, the way the files are turned. Print one J side, one IIC side and two end bars, or the file with all four on one bed.

## Putting it together

1. Pin the bottom end bar to the brick's motor end. It takes three of the brick's five end holes.
2. Push pins into the brick's four side holes, and into both ends of both end bars.
3. Hold the top end bar in place and slide each side on from its side. It takes all its pins at once.
