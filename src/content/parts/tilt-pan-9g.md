---
title: Servo tilt-pan head
summary: A tilt table and a pan head for a small camera, each driven by a 9 g servo.
group: cameras
order: 20
status: proven
facts:
- label: Tilts
  value: From 20° past flat one way to 140° the other
- label: Prints
  value: '6: a frame, two gear arms, a table, a pan frame, a spline plate'
- label: Camera mounts on
  value: 4 × 5 LEGO pin holes, on the top and on one side
hardware:
- 2 9 g micro servos, with their tab screws and a short horn screw
- 1 LEGO axle, 3 studs long
- 8 LEGO friction pins, 2 studs long
source: https://github.com/League-Robotics/cad-cam-models/tree/main/tilt9g
pieces:
- id: frame
  label: Frame
  note: The 9 g gripper's frame with three more LEGO layers under the servo
- id: spline_arm
  label: Driven arm
  note: Presses onto the tilt servo's spline
- id: bottom_arm
  label: Bottom arm
  note: The gripper's idler arm turned over; turns on the LEGO axle
- id: table
  label: Table
  note: 3 × 7 pin holes, pinned across both arms
- id: spline_plate
  label: Spline plate
  note: Pins to the middle of the table; the pan servo's spline presses in
- id: pan_frame
  label: Pan frame
  note: Holds the pan servo upside down; the camera pins to its top or side
- id: servo
  label: Tilt servo
  bought: true
- id: pan_servo
  label: Pan servo
  bought: true
prints:
- title: Frame
  set: Tilt
  note: Print 1
- title: Driven arm
  set: Tilt
  note: Print 1; the same as the 9 g gripper's
- title: Bottom arm
  set: Tilt
  note: Print 1; the 9 g gripper's idler arm
- title: Table
  set: Tilt
  note: Print 1
- title: Pan frame
  set: Pan
  note: Print 1
- title: Spline plate
  set: Pan
  note: Print 1
---


## How it works

The tilt half is the [geared gripper](/parts/gripper/)'s 9 g servo frame with three more LEGO layers under the servo: a plate, a layer for a second arm, and another plate. Leave out the gripper's idler arm and the driven arm can fold flat over the servo. A second arm, turned over, turns on a LEGO axle in the new layer, on the same line as the servo's shaft. The table pins across both arms, so it is held on both sides of the servo and tilts about the shaft. The frame still works as a gripper frame.

The pan half pins onto the middle 3 × 3 holes of the table. The pan servo hangs upside down in the pan frame, and its spline presses into the spline plate on the table. When the servo turns, it turns its own body, the frame and the camera. The pan frame is an L with a 4 × 5 grid of pin holes on its top and another down one side, so the camera can pin on either.

Tilt comes first, then pan.

## Printing

Every file is already turned the way it should print, so don't rotate it. Print one of each. The driven arm and the bottom arm are the same prints as the 9 g gripper's driven and idler arms.

## Putting it together

1. Push the driven arm into the frame from the side, as for the gripper.
2. Slide the tilt servo in from the front under the arm, lift it onto the spline, and screw up through its tabs. The holes in the two bottom plates let the screwdriver through.
3. Slide the bottom arm in, turned over, and push the 3-stud axle up through the bottom plate, the arm and the plate above it.
4. Pin the table across the two arms with four 2-stud pins.
5. Drop the pan servo into the pan frame with its wire out of the open side, and screw down through its tabs.
6. Press the spline plate onto the pan servo's spline and screw the short horn screw down through the plate into the spline.
7. Pin the spline plate to the middle of the table with four 2-stud pins.

The frame's LEGO wall has Technic pin holes, so the head mounts onto a LEGO-compatible robot.
