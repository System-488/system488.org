---
title: Geared gripper
summary: A two-jaw gripper, made as parts that combine. A frame for the motor (9 g servo, Nezha motor or standard servo), a mount for the robot, a caster post for the height, and swappable jaws.
kind: assembly
kits: [nezha, cutebot-pro]
group: grippers
order: 10
status: proven
facts:
- label: Frames
  value: 9 g servo, Nezha motor, standard servo
- label: Mounts
  value: two-plate robot, Cutebot Pro
- label: Jaws
  value: ball, cube, low cube, short cube, can
- label: Stands on
  value: An EV3 ball caster ahead of the jaws
hardware:
- 'The motor: a 9 g micro servo, an ELECFREAKS Nezha motor or a standard servo'
- 'Cross axles: one 3 units long for the 9 g frame, 2 units for the others'
- EV3 ball caster
- Friction pins, 2 units long
- Glue; 2 M3 socket-head screws for the Cutebot Pro
source: https://github.com/League-Robotics/cad-cam-models/tree/main/gripper
pieces:
- id: frame
  label: 9 g frame
  note: 'The main frame: a floor of pin holes, the servo standing on it'
- id: tab
  label: Cutebot Pro tab
  note: Lies on the robot's nose over its bosses; pins into the frame's back wall
- id: post
  label: Caster post
  note: Pins into the front of the frame's floor and carries the caster
- id: spline_arm
  label: Driven gear arm
  note: Presses onto the servo spline
- id: idler_arm
  label: Idler gear arm
  note: Turns on the cross axle
- id: cube_left
  label: Cube jaw, left
  note: On the driven arm
- id: cube_right
  label: Cube jaw, right
  note: On the idler arm
- id: servo
  label: 9 g servo
  bought: true
- id: axle
  label: Cross axle
  note: 3 units long
  bought: true
- id: pins
  label: Friction pins
  note: 2 units long
  bought: true
prints:
- title: 9 g servo frame
  set: Frames
  note: The two-plate robot and the Cutebot Pro use this one
- title: Nezha motor frame
  set: Frames
  note: Takes the Cutebot caster post
- title: Standard servo frame
  set: Frames
  note: No caster post yet
- title: Driven arm, 9 g servo
  set: Gear arms
  note: On the servo spline
- title: Driven arm, Nezha motor
  set: Gear arms
  note: Cross hub on the motor's axle
- title: Driven arm, standard servo
  set: Gear arms
  note: On the servo spline
- title: Idler arm
  set: Gear arms
  note: Every frame; turns on a cross axle
- title: Two-plate robot block
  set: Mounts
  note: Between two 11 × 19 plates 3 units apart
- title: Cutebot Pro tab
  set: Mounts
  note: Screws to the nose's two bosses
- title: Cutebot post
  set: Caster posts
  note: The Cutebot Pro, and the Nezha frame
- title: Level post
  set: Caster posts
  note: Two-plate robot; cube jaws 16.4 mm off the ground
- title: Low post
  set: Caster posts
  note: Two-plate robot; cube jaws 8.4 mm off the ground
- title: Front post
  set: Caster posts
  note: Two-plate robot; cube jaws 0.4 mm off the ground; not for the can jaws
- title: Cube jaw, left
  set: Jaws
  note: For a 26 mm foam cube
- title: Cube jaw, right
  set: Jaws
  note: For a 26 mm foam cube
- title: Low cube jaw, left
  set: Jaws
  note: Reaches down to a cube on the floor
- title: Low cube jaw, right
  set: Jaws
  note: Reaches down to a cube on the floor
- title: Short cube jaw, left
  set: Jaws
  note: 32 mm tall, for a gripper near the floor
- title: Short cube jaw, right
  set: Jaws
  note: 32 mm tall, for a gripper near the floor
- title: Ball jaw, left
  set: Jaws
  note: For a 40 mm ball; needs supports
- title: Ball jaw, right
  set: Jaws
  note: For a 40 mm ball; needs supports
- title: Can jaw, left
  set: Jaws
  note: For a 66 mm drink can
- title: Can jaw, right
  set: Jaws
  note: For a 66 mm drink can
---


## How it works

Two printed gear arms mesh like a pair of 24-tooth gears. The motor turns one arm, and the other arm turns the opposite way on a cross axle, so the jaws close together. The jaws pin onto the arms with friction pins, so you can swap them for what you want to pick up.

The gripper comes as parts that combine:

- **A frame for your motor.** The 9 g servo frame is the main one. The Nezha motor frame and the standard servo frame take the same arms and jaws.
- **A mount for your robot.** The two-plate robot's block and the Cutebot Pro's tab both pin into the 9 g frame's back wall.
- **A caster post.** It pins onto the front of the frame and carries an EV3 ball caster, so the gripper rides at a set height. There is one post per height.
- **A pair of jaws.**

## What to print

| Robot | Frame | Mount | Caster post | Driven arm |
|---|---|---|---|---|
| Two-plate robot | 9 g servo | Two-plate block | Level, low or front | 9 g servo |
| Cutebot Pro | 9 g servo | Cutebot Pro tab | Cutebot | 9 g servo |
| Nezha motor | Nezha motor | (none yet) | Cutebot | Nezha motor |
| Standard servo | Standard servo | (pin it on) | (none yet) | Standard servo |

Every set also needs the idler arm and a pair of jaws.

The Nezha frame's front was redone in December 2026 so the caster post fits. That version hasn't been printed yet, and it has no robot mount yet. The standard servo frame has no caster post yet.

## Printing

Every file is already turned the way it should print, so don't rotate it. Print one frame, the driven arm for your motor, the idler arm, one mount and one caster post for your robot, and a left and a right of whichever jaw you want.

- **Frames** print as the files are turned. The 9 g frame prints on its back wall.
- **Mounts** print flat.
- **Caster posts** print on their back face. Each has its name on its top.
- **Cube and low cube jaws** print on their outer face, with the gripping texture up. **Can jaws** print flat. **Ball jaws** stand on the cup and need supports under the base.

## Putting it together

**On a servo** (9 g or standard):

1. Slide both gear arms into the frame from the side, with their teeth meshed so the two jaws will be level.
2. Push the cross axle through the frame and the idler arm.
3. Set the servo to the angle you want for closed, then fit the frame over it so the spline presses into the driven arm.
4. Screw through the servo's tabs into the frame.

**On the Nezha motor:**

1. Set both gear arms in the frame's channel with their teeth meshed so the two jaws will be level. The driven arm, with the cross-shaped hole, goes on the motor's side.
2. Push a cross axle in through the frame's front wall into each arm's hub, so it reaches the motor's face.

**Then, for every frame:**

1. Pin a jaw to each gear arm with two friction pins. The left jaw goes on the driven arm.
2. Pin the mount to the frame's back wall. On the two-plate robot, the block pins up into the top plate's front three rows first, and the wall rows you use set the height.
3. Pin the caster post into the two front holes of the frame's floor, and pin the caster onto the post.
4. Glue the pinned joints once everything fits.

The frames are covered in pin holes, so a gripper can also pin straight onto any robot on the same grid.
