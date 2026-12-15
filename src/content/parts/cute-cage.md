---
title: Cute Cage
summary: A lighter cage for the ELECFREAKS Cutebot Pro. A frame at the front, flat pin-hole decks over the wheels, and the battery and micro:bit left open. 13 prints.
kits: [cutebot-pro]
group: robots
order: 15
status: draft
facts:
- label: Fits
  value: ELECFREAKS Cutebot Pro
- label: Prints
  value: '13: 8 designs, 5 of them printed twice'
- label: Mounts with
  value: 8 M3 screws into the robot's own bosses and screw holes
- label: Joins with
  value: Friction pins on one 8 mm grid
hardware:
- 4 M3 × 6 screws for the lower deck
- 4 M3 screws for the upper deck, about 4 mm longer than the robot's own screws there
- 32 friction pins, 2 units long, and 2 more for the caster
- An EV3 ball caster, in place of the robot's own casters
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/cute_cage.scad
pieces:
- id: nose
  label: Nose
  note: On the lower deck, screwed to the two front bosses; the caster pins onto its front
- id: crossbar
  label: Cross bar
  note: Across the lower deck, screwed to the two side bosses; carries the corner posts
- id: side_l
  label: Side frame, left
  note: Ahead of the wheel; its front column is the corner post
- id: side_r
  label: Side frame, right
- id: fbar
  label: Front bar
  note: In front of the micro:bit
- id: riser_l
  label: Riser, left
  note: On the upper deck, screwed down; holds up the beam
- id: riser_r
  label: Riser, right
- id: rail_l
  label: Side rail, left
- id: rail_r
  label: Side rail, right
- id: plate_l
  label: Plate, left
  note: Over the wheel
- id: plate_r
  label: Plate, right
- id: beam_l
  label: Beam, left
  note: Beside the battery
- id: beam_r
  label: Beam, right
- id: pins
  label: Friction pins
  note: 32, 2 units long
  bought: true
- id: screws
  label: M3 screws
  note: '8'
  bought: true
prints:
- title: Nose
  set: Lower deck
  note: Print 1
- title: Cross bar
  set: Lower deck
  note: Print 1
- title: Side frame
  set: Front
  note: Print 2, one for each side
- title: Front bar
  set: Front
  note: Print 1
- title: Riser
  set: Top
  note: Print 2
- title: Side rail
  set: Top
  note: Print 2
- title: Plate
  set: Top
  note: Print 2
- title: Beam
  set: Top
  note: Print 2
---


## How it works

The Cute Cage is a lighter version of the [Cutebot Pro cage](/parts/cutebot-pro-cage/). It has a frame around the front of the robot and a flat deck of pin holes over each wheel. The battery and the micro:bit stay open, so you can change the battery and pull out the micro:bit without taking anything off.

Like the bigger cage, it is built on the Cutebot Pro's own 8 mm grid. Every boss and hole on the robot lines up with the pin holes in the cage, so every piece pins to its neighbours with ordinary 2-unit friction pins.

Four pieces screw to the robot:

- The **nose** and the **cross bar** go on the lower deck, on the robot's four bosses.
- The two **risers** go on the upper deck. They use the places of the robot's own screws at the corners of the upper deck. Take out the robot's screws and use longer ones through the risers.

The **side frames** stand on the ends of the cross bar, one ahead of each wheel. The **front bar** spans between them, in front of the micro:bit. On top, each side has a **side rail**, a **plate** and a **beam**, pinned side by side. The rail sits on the side frame and the beam sits on the riser's posts.

Take the robot's own casters off. An EV3 ball caster pins onto the front of the nose.

The top layer clears the tyres by less than a millimetre. This model was made from photos of the first printed cage, so check the fit on your own robot before you print the whole set.

## Printing

Each file is already turned flat on the bed. Print one nose, one cross bar and one front bar, and two of each of the others. The left and right pieces are the same print.

## Putting it together

1. Take off the robot's casters.
2. Screw the nose and the cross bar to the lower deck.
3. Take out the four screws at the corners of the upper deck. Screw the risers down in their place.
4. Pin a side frame onto each end of the cross bar.
5. Pin the side rails onto the side frames, and the front bar between the corner posts and the rails.
6. Pin each beam onto its riser's posts. Then pin the plate between the beam and the side rail.
7. Pin the ball caster onto the front of the nose.
