---
title: Cutebot Pro cage
summary: A LEGO cage around the ELECFREAKS Cutebot Pro. It gives the robot flat pin-hole surfaces on the top, the sides, the front and the back, and a front mount for a ball caster or a gripper.
group: robots
order: 10
status: draft
facts:
- label: Fits
  value: ELECFREAKS Cutebot Pro, measured from a 3D scan
- label: Prints
  value: '18: 11 designs, 7 of them in left and right pairs'
- label: Mounts with
  value: 8 M3 screws into the robot's own bosses
- label: Joins with
  value: LEGO Technic pins on one 8 mm grid
hardware:
- 8 M3 × 6 socket-head screws
- 85 LEGO friction pins, 2 studs long
- A LEGO EV3 ball caster, in place of the robot's own casters
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/cutebot_cage.scad
pieces:
- id: nose
  label: Nose
  note: On the lower deck, screwed to the two front bosses
- id: lobe_l
  label: Lobe, left
  note: On the front lobe, screwed to its boss
- id: lobe_r
  label: Lobe, right
- id: rail_l
  label: Rail, left
  note: On the upper deck, screwed to two bosses
- id: rail_r
  label: Rail, right
- id: wall_l
  label: Wall, left
  note: Stands on the rail and holds up the wheel deck
- id: wall_r
  label: Wall, right
- id: front_l
  label: Front bulkhead, left
  note: In front of the wheel
- id: front_r
  label: Front bulkhead, right
- id: skirt_l
  label: Skirt, left
  note: Outside the wheel
- id: skirt_r
  label: Skirt, right
- id: deck_l
  label: Wheel deck, left
  note: The big flat top over the wheel
- id: deck_r
  label: Wheel deck, right
- id: rear
  label: Rear bulkhead
  note: The full width behind the robot
- id: fwall
  label: Front wall
  note: The full width; the caster or a gripper pins into its bottom row
- id: fside_l
  label: Front side, left
- id: fside_r
  label: Front side, right
- id: fdeck
  label: Front deck
  note: With an opening over the micro:bit, so it still lifts out
- id: pins
  label: LEGO pins
  note: 85, 2 studs long
  bought: true
- id: screws
  label: M3 screws
  note: 8, 6 mm long
  bought: true
prints:
- title: Nose
  set: Lower deck
  note: Print 1
- title: Lobe, left
  set: Lower deck
  note: Print 1
- title: Lobe, right
  set: Lower deck
  note: Print 1
- title: Rail, left
  set: Upper deck
  note: Print 1
- title: Rail, right
  set: Upper deck
  note: Print 1
- title: Wall, left
  set: Upper deck
  note: Print 1
- title: Wall, right
  set: Upper deck
  note: Print 1
- title: Front bulkhead, left
  set: Around the wheels
  note: Print 1
- title: Front bulkhead, right
  set: Around the wheels
  note: Print 1
- title: Skirt, left
  set: Around the wheels
  note: Print 1
- title: Skirt, right
  set: Around the wheels
  note: Print 1
- title: Wheel deck, left
  set: Around the wheels
  note: Print 1
- title: Wheel deck, right
  set: Around the wheels
  note: Print 1
- title: Rear bulkhead
  set: Around the wheels
  note: Print 1
- title: Front wall
  set: Front
  note: Print 1
- title: Front side, left
  set: Front
  note: Print 1
- title: Front side, right
  set: Front
  note: Print 1
- title: Front deck
  set: Front
  note: Print 1
---


## How it works

The cage is a ring of LEGO pin-hole walls around the Cutebot Pro, with flat decks on top. It gives you surfaces to attach things to in every direction: decks over the wheels and in front of the micro:bit, skirts on the sides, a rear bulkhead, and a full-width front wall.

Every boss and hole on the Cutebot Pro sits on one 8 mm grid, and its two decks are two grid units apart. So the whole cage is built on a single 3D grid of LEGO cells, and every piece pins to its neighbours with ordinary 2-stud Technic pins.

Four pieces screw straight onto the robot's own M3 bosses. The nose and the two lobes go on the lower deck, and the two rails go on the upper deck. Each screw sits in a half-height cell, so the screw head is below the top of the piece. Nothing else is built on top of a screw.

The middle of the robot stays open from the upper deck up. You can still change the battery without taking the cage off. The front deck has an opening over the micro:bit, so the micro:bit still lifts out, and the front wall has windows in front of the headlights.

Take the robot's own casters off. A LEGO EV3 ball caster pins into the bottom row of the front wall. The [geared gripper](/parts/gripper/)'s 9 g frame pins into the same row.

This is a draft. It was designed from a 3D scan of the robot, so check the fit on your own robot before you print the whole set.

## Printing

Each file is already turned flat on the bed. Print one of each: 18 prints in all. The left and right pieces are mirror images of each other.

## Putting it together

1. Take off the robot's casters.
2. Screw the nose and the two lobes to the lower deck, and the two rails to the upper deck. A 2.5 mm hex key reaches every screw.
3. Pin the front bulkheads to the lobes, the walls onto the rails, and the skirts between the front and rear bulkheads.
4. Pin the wheel decks on top of the walls, skirts and bulkheads.
5. Pin the front wall to the nose, add the front sides, and pin the front deck on top.
6. Pin the ball caster, or a gripper, into the front wall's bottom row.
