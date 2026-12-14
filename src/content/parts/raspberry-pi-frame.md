---
title: Raspberry Pi frame
summary: An open LEGO frame around a Raspberry Pi 4, with pin holes on every face and windows for the ports.
group: frames
order: 10
status: draft
facts:
- label: Fits
  value: Raspberry Pi 4
- label: Size
  value: 11 × 11 LEGO units, 5 high
- label: Prints
  value: '5: a base, two side windows, two top bars'
- label: Mounts with
  value: LEGO Technic pins
hardware:
- 8 LEGO friction pins, 2 studs long
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/pi_frame.scad
pieces:
- id: base
  label: Base
  note: Two end bars, two deck bars and the four posts the Pi sits on
- id: window_a
  label: Side window
  note: Two rails and two posts
- id: window_b
  label: Other side window
  note: The same print turned round
- id: top_bars
  label: Top bars
  note: Two of the same print
- id: pins
  label: LEGO pins
  note: 8, 2 studs long
  bought: true
- id: pi
  label: Raspberry Pi 4
  note: A rough stand-in, from the published drawing
  bought: true
prints:
- title: Base
  set: Frame
  note: Print 1
- title: Side window
  set: Frame
  note: Print 2
- title: Top bar
  set: Frame
  note: Print 2
- title: All five pieces
  set: One bed
  note: The base, both windows and both top bars on one bed, 114 × 164 mm
---


## How it works

The frame is the edges of a box around the Pi, with LEGO pin holes on every face, so you can attach it to a robot from any side. It has the same 11 × 11 footprint as our [Nezha brick cage](/parts/nezha-brick-cage/).

The Pi lies flat in the middle on four posts. Each post is a 6 mm support with a thin pin on top that goes through one of the Pi's mounting holes. You melt the top of the pin down over the board to hold it. We copied the posts from a Yahboom mount that fits a Pi.

The board sits high enough that its ports line up with the open sides. USB and Ethernet come out of one end, power and HDMI out of a side window, and the SD card out of the other end.

This is a first draft. Check the fit on your own Pi before you build on it.

## Printing

Every file is already turned the way it should print. The base prints on its bottom, the windows on their outer faces and the top bars on their tops. Print one base, two windows and two top bars, or the file with all five on one bed.

## Putting it together

1. Set the Pi on the base's four posts, with the pins through its mounting holes.
2. Melt the top of each pin down over the board. This is permanent.
3. Push pins into both ends of the base's two end bars and the two top bars.
4. Slide each side window on from its side, onto those pins.
