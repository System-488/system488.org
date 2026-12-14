---
title: Caster drop plate
summary: A five-hole LEGO beam with its middle three holes 3.5 mm lower, to set a caster at the right height.
group: frames
order: 50
status: proven
facts:
- label: Holes
  value: 5 in a row; the middle 3 are 3.5 mm lower
- label: Prints
  value: 1, flat on a hole face
- label: Mounts with
  value: LEGO Technic pins
hardware:
- LEGO pins to attach it
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/caster_drop_plate.scad
pieces:
- id: plate
  label: Drop plate
  note: One hole, down 3.5 mm, three holes, back up, one hole
prints:
- title: Drop plate
  set: Plate
  note: Print 1
- title: Four drop plates
  set: Plate
  note: Four on one bed
---


## How it works

It is a LEGO beam five holes long. The two end holes are where a normal beam's would be. The middle three sit 3.5 mm lower. Pin the ends to the robot and the caster to the middle holes, and the caster sits 3.5 mm lower than it would on a straight beam.

We made it for the caster at the front of a robot on 86 mm wheels.

## Printing

Print it flat on one of its hole faces, the way the file is turned. The four-plate file has four of them on one bed.

## Putting it together

1. Pin the two end holes to the robot.
2. Pin the caster to the three lower holes.
