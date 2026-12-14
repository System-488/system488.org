---
title: 5 × 5 L bracket
summary: Two 5 × 5 grids of LEGO pin holes at a right angle, with flat inside faces.
group: frames
order: 40
status: proven
facts:
- label: Legs
  value: 2, each a 5 × 5 grid of pin holes
- label: Prints
  value: 1, on the outer face of one leg
- label: Mounts with
  value: LEGO Technic pins
hardware:
- LEGO friction pins, 2 studs long
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/l_bracket.scad
pieces:
- id: bracket
  label: L bracket
  note: From outside, each leg looks like a 5 × 5 plate of holes
- id: pins
  label: LEGO pins
  note: A few 2-stud pins
  bought: true
prints:
- title: L bracket
  set: Bracket
  note: Print 1
- title: Two L brackets
  set: Bracket
  note: Two side by side on one bed
---


## How it works

Two legs meet at a right angle. Each leg is one LEGO unit thick and has a full 5 × 5 grid of pin holes, so from outside it looks like a 5 × 5 plate.

The holes go in from the outside only. A 2-stud pin goes all the way in, and its other half stands out of the outer face for the next part. A 1 mm skin covers the holes on the inside, so the inside faces are flat.

The row of holes along the corner belongs to both legs. Those holes take turns: the first, middle and last go up through the bottom leg, and the other two go in through the upright leg.

## Printing

Print it on the outer face of one leg, the way the file is turned. That leg's holes stand upright and the other leg's lie on their side. Use the file with two brackets if you need a pair.

## Putting it together

Push 2-stud pins into the outer faces, then press the parts you want to join onto the pins that stand out.
