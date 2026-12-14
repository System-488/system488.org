---
title: TT motor case
summary: Cases that give a TT gearmotor with an encoder LEGO pin holes. Three or five units high.
group: frames
order: 60
status: draft
facts:
- label: Fits
  value: The red TT gearmotor with its encoder cover
- label: Size
  value: 11 LEGO units long, 3 or 5 high
- label: Prints
  value: '2: the case and its cap'
- label: Mounts with
  value: LEGO Technic pins
hardware:
- 'For the 3-unit case with screws: 4 M3 self-tapping screws'
source: https://github.com/League-Robotics/cad-cam-models/blob/main/scad/tt_motor_case.scad
pieces:
- id: body5
  label: Case, 5 units
  note: Back row of pin holes, and rails above and below the motor with holes through their faces
- id: cap5
  label: Cap, 5 units
  note: Closes the shaft side; four hooks click into windows in the rails
- id: motor
  label: TT gearmotor
  bought: true
prints:
- title: Case
  set: 5 units high
  note: Print 1
- title: Cap
  set: 5 units high
  note: Print 1
- title: Case
  set: 3 units high, pegged cap
  note: Print 1
- title: Cap with pegs
  set: 3 units high, pegged cap
  note: Print 1
- title: Case
  set: 3 units high, screwed cap
  note: Print 1; for M3 self-tapping screws
- title: Cap for screws
  set: 3 units high, screwed cap
  note: Print 1
---


## How it works

The case holds a red TT gearmotor, the kind with an encoder cover, and gives it LEGO pin holes. It is 11 units long. The motor lies along the robot's plate with its shaft pointing out of the side of the robot and its connector facing in. A row of pin holes one unit deep runs along the back and stands on the plate. The motor itself hangs past the plate's edge.

The motor drops into the case from the shaft side, and a flat cap closes it. The cap has holes for the shaft and for the small nubs on the motor. There is an opening at the motor end for the connector's plug.

There are two heights:

- **3 units high.** The side walls are thin and notched around the round part of the motor. The cap is held by four pegs that press into the case past each end of the motor, or by four M3 self-tapping screws if you print the screw version.
- **5 units high.** Thicker rails run above and below the motor, with pin holes through their faces. The cap has four hooks that slide down inside the rails and click into windows. To take the cap off, press each hook in through its window with a small screwdriver.

This is still a mockup. The 3-unit case was changed after a first test print, and neither size is finished.

## Printing

Every file is already turned the way it should print. The case prints on its back face, and the cap flat. Print one case and the cap that goes with it.

## Putting it together

1. Lower the motor into the case from the open side, with its connector toward the back row of holes.
2. Put the cap on over the shaft. Press the pegs or the hooks home, or drive in the four screws.
3. Pin the back row of holes to the robot's plate.
