---
title: USB battery frame
summary: A LEGO sleeve a small USB battery slides into. One shape, printed twice and pinned together.
group: frames
order: 30
status: draft
facts:
- label: Fits
  value: A USB battery 103 × 27.25 × 25.25 mm, with rounded edges
- label: Size
  value: 6 × 6 LEGO units across, 11 long
- label: Prints
  value: 2 of the same half
- label: Mounts with
  value: LEGO Technic pins
hardware:
- 4 LEGO friction pins, 2 studs long, to join the halves
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/battery_frame.scad
pieces:
- id: half_a
  label: Half
  note: A U shape, open toward the other half
- id: half_b
  label: Other half
  note: The same print turned round
- id: pins
  label: LEGO pins
  note: 4, 2 studs long, across the split
  bought: true
prints:
- title: Half
  set: Frame
  note: Print 2
- title: Both halves together
  set: Frame
  note: Print 1 instead of the single half
---


## How it works

The frame is a sleeve around the battery, like a bun around a hot dog. The battery stands 7.6 mm out of each open end. Every outside face has a full grid of LEGO pin holes, so you can attach things anywhere.

It is made of two halves split down the middle. Both halves are the same shape: turn one round and it fits the other. Four pins across the split hold them together. Two ribs along the inside of each side grip the battery.

We would have liked it 5 units wide, but that leaves the wall beside the battery too thin for pin holes, so it is 6.

This is a first draft, made around one particular battery. Measure yours: it needs to be about 103 × 27 × 25 mm.

## Printing

Print two halves, each lying on its outer side with the U open upward, the way the file is turned. Use the file with both halves if they fit on your bed together.

## Putting it together

1. Push the four pins into the holes in the split face of one half, two near each end.
2. Lay the battery in that half.
3. Press the other half on over the pins.
