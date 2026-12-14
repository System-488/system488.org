---
title: HuskyLens tray
summary: A LEGO tray for the DFRobot HuskyLens AI camera. The board drops in and two M3 screws hold it.
group: cameras
order: 30
status: draft
facts:
- label: Holds
  value: DFRobot HuskyLens (SEN0305)
- label: Prints
  value: 1, back face down, no supports
- label: Mounts with
  value: LEGO Technic pins
hardware:
- 2 M3 × 8 screws, with M3 heat-set inserts or nuts
- LEGO pins to attach it
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/huskylens_case.scad
pieces:
- id: tray
  label: Tray
  note: Two columns of pin holes, a foot under the tab with six holes from underneath, a notch for the camera
prints:
- title: Tray
  note: Print 1
---


This is a first draft. The board sizes come from a model someone else drew of the HuskyLens, and they haven't been checked against a real board yet.

## How it works

The HuskyLens drops into the tray screen up, with the camera looking out through a notch in the back. It lies on two ledges and rests its bottom tab on a block, and two M3 screws go through the holes in the tab into that block. The USB and UART sockets, the function dial and the learn button stay free.

A column of LEGO pin holes stands on each side of the board, five cells tall. The holes alternate: front to back in every other cell, and in from the side in the ones between. Under the tab, between the two cables, a 3 × 2 foot has six holes coming up from underneath, so you can stand the camera upright on a LEGO plate.

One thing we know is wrong: the right-hand column covers the microSD slot.

## Printing

Print one, back face down, the way the file is turned. The pocket opens upward, so it needs no supports.

## Putting it together

1. Press two M3 heat-set inserts into the holes under the tab. Or use M3 screws with nuts: the holes go right through.
2. Drop the HuskyLens in, screen up, tab and cables toward the foot.
3. Screw it down through the two holes in its tab.
4. Pin the tray to your robot with the side columns, or stand it on a plate with the foot.
