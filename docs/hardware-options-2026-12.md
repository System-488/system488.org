# Hardware options for System 488 builds

Discussion notes, 13–14 December 2026. Prices and availability are as found on 13 December 2026 and will drift. Items marked **(unverified)** came from memory or were not confirmed against a primary source; the list in [Open questions](#open-questions-and-things-to-verify) collects them.

## Summary

- Both big K-8 competition partnerships broke up in 2026 (FIRST and LEGO; VEX and RECF). Hardware lock-in is loosening across the field, which makes a vendor-neutral, printable standard more viable than it was a year ago.
- VEX's top and bottom tiers have easy substitutes. The VEX IQ tier (large snap-together plastic, smart motors) is the hard one to replace.
- Serial bus servos are a workable stand-in for VEX IQ smart motors. Feetech STS3215 in a fast gear ratio is the pick for drive wheels; Hiwonder is fine for arms but not for wheels.
- The SparkFun XRP controller is effectively the top-tier System 488 electronics stack already built: microcontroller, motor drivers, IMU, Qwiic and radio on one open board, with Blockly, MicroPython and WPILib support. Print a System 488 body for it and ignore the stock chassis.
- Proposed ladder: Edison, then Cutebot Pro, then Nezha, then an XRP-based build, then FTC/FRC.

## 1. Why now: the competition landscape

### FIRST and LEGO

- LEGO Education declined to renew its partnership with FIRST. 2026-27 is the last FIRST LEGO League season.
- LEGO will run its own season starting 2027-28. One team blog describes it as "LEGO League", launching August 2027 for ages 5–16 on the LEGO Education Computer Science & AI kits.
- FIRST is building replacement K-8 programs for 2027-28 with new names and new technology. SPIKE Prime and Essential stay supported through 2028-29.
- Early details relayed by FIRST in Alaska: grades 3 and up play a fully autonomous game on the existing field tables, with a new robot, new coding environment and new build system. The full reveal is expected in spring 2027.
- LEGO stopped selling SPIKE Prime and SPIKE Essential in June 2026.

### VEX and RECF

- VEX sued the REC Foundation in April 2026, claiming about $10.3M owed. On 10 May 2026 VEX ended the relationship and moved competition administration to a new nonprofit, the Global Robotics and Science Foundation. RECF has counterclaimed for more than $8M.
- RECF now runs its own competitions (Engage, Achieve, Inspire). They accept VEX IQ and V5-legal robots. Registration is $175 per team.
- AndyMark is a parts source for Achieve and Inspire. Achieve robots may mix V5, AndyMark Robits and TETRIX MAX structure but still require V5 electronics.
- RECF has said it plans to allow 3D-printed parts and a wider hardware choice.
- There are two world championships in spring 2027: VEX Worlds in Las Vegas and RECF's in St. Louis.

### What it means for an open standard

- K-8 competition goes from two governing bodies to four in 2027-28. Schools and local event hosts have to pick sides.
- RECF opening to printed parts, WRO going open-hardware in 2026 and FIRST leaving LEGO all point the same way: less vendor lock-in.
- Schools hold SPIKE and VEX IQ kits with an uncertain league home. A platform-agnostic local event has an opening.
- Any bulk purchase at the VEX IQ tier should wait for FIRST's spring 2027 hardware reveal.

## 2. Equivalents for the VEX tiers

VEX's ladder is GO (plastic, grades 3–5), IQ (larger snap-together plastic, grades 4–8), then EXP and V5 (bolt-together metal; EXP is the classroom line, V5 the competition line).

| VEX tier | VEX price | Nearest off-the-shelf | Assembled from open parts |
|---|---|---|---|
| GO | Education kit from $224.49 | ELECFREAKS Nezha Inventor's Kit V2, from $149 (400+ blocks, 4 TT motors, 4 servos, 7 sensors) | Edison, micro:bit, Cutebot, joystick:bit |
| IQ | $479.99 education kit (4 motors); $699.99 competition kit (6 motors) | Nezha Pro kits, $219–229 and up; used SPIKE Prime | Nezha Pro board or XRP controller, System 488 beams, printed parts, bus servos |
| EXP / V5 | Not listed without a quote | REV DUO, goBILDA, AndyMark Robits, TETRIX MAX | Any of those structures driven by REV Expansion Hubs plus a Raspberry Pi |

### GO tier

Already covered by current League hardware. The Nezha Inventor's Kit is the cheap option if a building-system kit is wanted in place of a fixed robot. It is Technic-compatible.

### IQ tier

VEX IQ is defined by large stiff snap beams, motors with built-in encoders, a multi-port brain, a gamepad and Python. Nothing on the market matches all of it.

- **Nezha Pro** is the closest electronics match: four motor ports, eight sensor ports, closed-loop motors, Technic-compatible blocks.
- **The gap is mechanical.** Technic-scale beams and pins are smaller and flex or pop under loads an IQ robot handles. A Nezha Pro robot is really a SPIKE Prime equivalent: fine for table games, weak for lifts and heavy game objects.
- **Closing the gap** means printing larger or reinforced beams and using serial bus servos as the smart motor (section 3). There is precedent one tier up: an FTC team publishes LayerOne, a printable structure system compatible with the goBILDA screw pattern.
- **SPIKE Prime** is secondhand only. Expect schools to shed kits after FIRST support ends in 2028-29.

### EXP / V5 tier

The FTC parts ecosystem covers this and is a step heavier-duty than V5.

- **REV DUO:** FTC Starter Kit V3.1 is $695 for mechanics. The Control Bundle is another $650 and can be skipped if hubs are already on hand.
- **goBILDA:** $899.99 list, $674.99 with the FTC team discount. Ball-bearing based and the stiffest of the group. Needs a hub.
- **AndyMark Robits:** Core Kit at $899.

## 3. Serial bus servos as smart motors

### What they are

Geared servos with a microcontroller inside. Each has an ID, takes addressed command packets over a shared wire, and reports back position and other telemetry. They daisy-chain: three wires per servo (ground, power, signal) and two connectors on each.

Brands discussed: **Hiwonder**, **Feetech** (Waveshare's ST3215 is the same servo rebadged) and **Dynamixel** as the premium reference.

### Models and prices

| Servo | Price | Feedback | Stall torque | Voltage |
|---|---|---|---|---|
| Hiwonder LX-16A | $16.99 direct | Potentiometer, 0–240° | 20 kg·cm at 7.4V | 6–8.4V |
| Hiwonder HTD-45H | $24.99 direct | 0–240° | 45 kg·cm at 11.1V | 9–12.6V |
| Feetech STS3215 (C001, 1:345) | $17 to $26.99 by reseller | 12-bit magnetic, 360°, multi-turn | 19.5 kg·cm at 7.4V | 7.4V |
| Feetech STS3215 (C018, 1:345) | Similar | Same | 30 kg·cm at 12V | 12V |
| Feetech STS3215-C044 (1:191) | Similar | Same | 27.4 kg·cm at 7.4V | 5–8.4V |
| Feetech STS3215-C046 (1:147) | Similar | Same | 14.4 kg·cm at 7.4V | 7.4V |
| Waveshare ST3215-HS | $21.99 | Same | 20 kg·cm at 12V | 6–12.6V |
| Dynamixel XL330-M288-T | $27.49 | 12-bit magnetic, 360° | 0.52 N·m at 5V | 5V |
| Dynamixel XL330-M077-T | $27.49 | 12-bit magnetic, 360° | 0.215 N·m at 5V | 5V |

Rated (continuous) torque is far below stall. For the STS3215: C001 about 5–6.5 kg·cm, C044 9 kg·cm, C046 4.8 kg·cm. Size mechanisms to the rated figure.

### How you command them

None take hobby PWM by default. All are packet-based serial on a single shared data wire: half-duplex UART at TTL levels, 8N1.

| | Hiwonder LX / HTD / HX | Feetech STS3215 | Dynamixel XL330 |
|---|---|---|---|
| Physical layer | Half-duplex UART, TTL, one signal wire | Half-duplex UART, TTL, one signal wire | Half-duplex UART, 3.3V logic, 5V tolerant |
| Baud | 115200 | 1 Mbps default, settable 38,400 to 1M | 57,600 default, 9,600 to 4M |
| Packet | `55 55 ID LEN CMD params CHK` | `FF FF ID LEN INSTR params CHK` | Protocol 2.0: `FF FF FD 00 ID LEN INSTR params CRC16` |
| Model | Command set (move, read position, set mode) | Read/write a register table | Read/write a register table |
| Position units | 0–1000 across 240° | 0–4095 across 360° | 0–4095 across 360° |
| Default ID | 1 | 1 | 1 |
| PWM input | No | No | Optional RC-PWM protocol setting |

- **Hiwonder:** "move to position P in T milliseconds", or "motor mode, speed −1000 to 1000"; query position, voltage, temperature. Command numbers are in the LewanSoul/Hiwonder Bus Servo Communication Protocol PDF. **(Command list unverified from memory.)**
- **Feetech:** write goal position, speed and acceleration into registers; read back position, speed, load, voltage, current. Mode (position, closed-loop speed, open-loop, step) is a register. Sync-write moves many servos in one packet. **(Mode register address unverified.)**
- **Dynamixel:** same register model with a CRC. Modes are current, velocity, position, multi-turn position and raw PWM.

### Driving the single wire

A normal UART has separate TX and RX, so they must be merged and the line released while the servo replies.

1. **Tri-state buffer** on TX with a direction GPIO. The vendors' reference circuit, and the reliable choice at 1 Mbps.
2. **Series resistor (about 1 kΩ) on TX**, RX tied straight to the line. Works at 115200, marginal at 1 Mbps. You read back your own transmitted bytes and must discard them.
3. **A ready-made board:** Hiwonder TTL/USB debugging board ($7.99), Waveshare ESP32 bus-servo boards, Robotis U2D2. Waveshare's General Driver for Robots ($27.99) combines an ESP32, a bus-servo port, two encoder-motor channels and a 9-axis IMU on 7–13V.

### One-pin UART with no adapter board (Hiwonder, 115200)

This works and needs no Hiwonder board.

- **Write-only is trivial:** connect a UART TX pin to the signal wire.
- **Reading back needs turnaround:** transmit with the hardware UART; wait for the last stop bit; disconnect TX from the pin (high-impedance); receive on the same pin; reconnect TX before the next command.
- **On the micro:bit's nRF52** the UART's TX and RX pin assignments are software-selectable, so RX can be pointed at the pin and TX connected or disconnected around each transmit. Re-selecting pins may need the UART disabled briefly, costing tens of microseconds.
- **Do not bit-bang.** A bit is 8.7 µs at 115200. Receive will drop bits whenever the radio or the CODAL scheduler interrupts. MicroPython software timing is nowhere near fast enough.
- **Electrical:** 220 Ω to 1 kΩ in series with the pin to limit current if both ends drive at once; a pull-up (about 10 kΩ to 3.3V) so the line idles high; check the servo's idle-high level is safe for a 3.3V pin before connecting directly.
- **Unknown:** how quickly a Hiwonder servo starts its reply. Put it on a scope first.

### micro:bit notes

- Hiwonder's 115200 works as-is.
- Feetech ships at 1 Mbps. Set each servo to 115200 once with a USB adapter and Feetech's debug tool. The micro:bit UART at 1 Mbps is **unverified**.
- The micro:bit has one hardware UART, shared with USB serial. Redirecting it to pins for the servo bus costs the USB console while it runs.

### Power

Power rides the same cable as data. A 2S LiPo (7.4V) runs the LX-16A and the 7.4V STS3215 variants. The HTD-45H and 12V STS3215 need 3S. The XL330 takes 5V.

### Which ones can drive wheels

Ground speed is computed from the no-load figure for a 65 mm wheel. Expect 20–30% less under load.

| Servo | No-load speed | On a 65 mm wheel | Encoder while spinning | Drive wheels? |
|---|---|---|---|---|
| Dynamixel XL330-M077 | 383 RPM at 5V | 1.30 m/s | Yes | Light robots only |
| Feetech STS3215-C046 | 106 RPM at 7.4V | 0.36 m/s | Yes | Yes |
| Waveshare ST3215-HS | 106 RPM | 0.36 m/s | Yes | Yes |
| Dynamixel XL330-M288 | 103 RPM at 5V | 0.35 m/s | Yes | Yes, light |
| Feetech STS3215-C044 | 86 RPM at 7.4V | 0.29 m/s | Yes | Yes, heavy robots |
| Feetech STS3215-C001 | 52 RPM at 7.4V | 0.18 m/s | Yes | Too slow |
| Hiwonder LX-16A | About 53–62 RPM | About 0.2 m/s | No | No |

- **C046 / ST3215-HS is the pick.** Roughly VEX IQ direct-drive speed (an IQ motor is about 120 RPM, **unverified**) with several times the torque. Waveshare sells the HS for wheeled robots and offers a flat-key shaft flange for wheels.
- **Trade spare torque for speed with a bigger wheel.** C046 on a 100 mm wheel: about 0.55 m/s with around 9 N of continuous push per wheel. C044 on a 100 mm wheel: about 0.45 m/s with nearly double the push.
- **XL330-M077 is fast and weak.** Robotis estimates continuous torque at 0.043 N·m, about 1.3 N of push per 65 mm wheel. Suits a sub-500 g robot on a smooth floor.
- **Hiwonder is out for drive.** Slowest, and its potentiometer gives no position feedback in motor mode. Keep it for arms, claws and lifts.

Firmware and mechanical notes for wheel use:

- In speed mode the Feetech position reading wraps every revolution (0–4095). Odometry means counting wraps; poll often enough never to miss more than half a turn (well under 280 ms at 106 RPM).
- The wheel's side load lands on the servo's output bearing. These servos have a rear idler shaft, so print a bracket that supports the wheel from both sides.
- All of these have splined servo horns, not a shaft socket. Print horn adapters to Technic axles or to System 488 parts.
- The Hiwonder and Feetech protocols differ. Mixing brands means two drivers; standardizing on Feetech avoids that.

### Suggested evaluation order

- 4 × Feetech STS3215 (start with the C046 ratio for drive)
- 2 × Hiwonder LX-16A
- One USB-to-bus adapter for each brand

## 4. Cutebot Pro-class robots

Criteria: LEGO-hole compatible (System 488), easy to program, accurate (wheel encoders plus a gyro), inexpensive. The Cutebot Pro is the baseline: $49.90 direct from ELECFREAKS on sale, around $72 from resellers, micro:bit not included.

Nothing found matches it on all four counts at its price. Every alternative either costs about double or needs a printed adapter to reach LEGO pitch.

| Robot | Price | Brain and languages | Encoders | Gyro | LEGO fit |
|---|---|---|---|---|---|
| DFRobot Maqueen Plus V3 | $69.90 | micro:bit; MakeCode, Python | Magnetic, onboard PID | None found | M3 holes; needs an adapter plate |
| SparkFun XRP | $119.95 kit; $94.95 without chassis | RP2350; Blockly, MicroPython, WPILib | Yes | 6-axis IMU | Chassis is meant to be printed; not LEGO pitch as shipped **(unverified)** |
| Arduino Alvik | $140 | ESP32 + STM32; blocks, MicroPython, Arduino | Hall-effect | 6-axis IMU | 4 Technic mount points, 8 M3 points |
| Makeblock mBot2 | $149.99 | ESP32 (CyberPi); blocks, Python | Optical, 1° | Yes | 8 mm pitch but M4 holes **(unverified)** |
| LEGO Technic Hub + Pybricks | $89.99 hub, motors extra | LEGO hub; MicroPython | In the Powered Up angular motors | Tilt sensor in hub | Native |

- **Maqueen Plus V3:** cheapest same-class swap. Removable N20 metal motors, closed-loop distance and angle moves, an 8×8 laser ranging sensor, and line-tracking and intersection recognition that run on the board instead of the micro:bit. No gyro and no LEGO-pitch holes were found; confirm before buying more than one.
- **Technic Hub with Pybricks:** the only natively LEGO successor to SPIKE Prime. Pybricks runs Python on the hub, and its 4.0 beta adds gyro-based absolute turns and coordinate moves for drive bases. Supply is the risk: in stock in the US, already retired in some European stores. Six AAs. With two angular motors a robot is well over $150 **(motors not priced)**. Pybricks also runs on used SPIKE Prime hubs, so those remain usable whatever LEGO does with its app.
- **Alvik:** meets every requirement including Qwiic, but it is a sealed ready-to-run robot at $140 with a top speed of 13 cm/s.
- **mBot2:** best motors of the group (200 RPM, 1.5 kg·cm) and an aluminum chassis, but $150 and tied to Makeblock's ecosystem.
- **LEGO Computer Science & AI kits:** $339.95 to $529.95 per kit for four students. Ruled out on cost.
- **Not checked:** BirdBrain Finch 2.0, Yahboom micro:bit kits.

## 5. The XRP as the top tier

### What it is

- **Controller board:** RP2350 with a Raspberry Pi RM2 radio (Wi-Fi and Bluetooth). The beta board used a Pico W (RP2040).
- **Motor control is on the board:** two DRV8411A H-bridge drivers, four motor connectors (6-pin, power plus encoder), four servo connectors. The drivers measure current, so torque control is possible.
- **Gyro:** LSM6DSO 6-axis IMU on the board.
- **Expansion:** two Qwiic connectors, line-follower and range-sensor connectors, two 40-pin expansion headers. Some header pins are shared with the onboard connectors.
- **Motors:** DG01D-E, TT form factor, Hall encoder, 1:48 plastic gearbox, 585 counts per revolution, 140 RPM at 4.5V, 0.15 N·m stall. $28.50 a pair or $15.95 each.
- **Software:** Blockly, MicroPython and WPILib all target the board. WPI's course modules are written for it.
- **Chassis:** open source (Onshape). SparkFun sells a kit without it so you print your own.

The **OTOS** (Optical Tracking Odometry Sensor) is not part of the XRP. It is a separate Qwiic add-on at $84.95 that fuses a PAA5160E1 optical floor sensor with its own 6-axis IMU and reports x, y and heading. It tracks up to 2.5 m/s and must be mounted 10 mm above the surface.

### Why buy the controller instead of assembling the equivalent

- One board replaces a microcontroller, a motor driver board and a gyro breakout, with no wiring between modules. For a kid's robot that removes most failure points.
- The software stack and curriculum come with it. That is the expensive part to reproduce; the hardware is commodity.

A System 488 body for it needs a mount for the controller, clips for TT motors and a battery holder.

### Against the Nezha

- **Better:** open design, four motor channels with encoders, onboard gyro, Qwiic, WPILib as a bridge to FRC, no lock-in to one vendor's motors.
- **Worse for younger kids:** motor and sensor cables are small JST connectors, fiddlier than the Nezha's RJ11 plugs, and nothing is LEGO-pitch until it is printed.
- **Weak motors:** fine for driving a light robot, poor for lifting. Bus servos (section 3) can cover arms, wired to a UART on the expansion headers; check the pin map for shared pins first.

### Cost against a $120-per-robot cap

- No-chassis kit: $94.95, including the controller, two motors, a servo, a rangefinder and a line sensor.
- SparkFun offers an educator and FIRST-team discount. Amount unknown.
- Set of 10 full kits: $1,199.50.
- The OTOS nearly doubles the cost, so it is an optional add-on, not part of the base build.

### Proposed ladder

1. Edison
2. Cutebot Pro (micro:bit)
3. Nezha (micro:bit or the ESP32 brick)
4. XRP controller in a printed System 488 body, with bus servos for mechanisms
5. FTC / FRC

## Open questions and things to verify

- FIRST's K-8 robot and build system for 2027-28: not yet shown. Decide on bulk IQ-tier purchases after the reveal.
- Which side the San Diego VEX hosts (STEAM Ahead Foundation, Sweetwater) took in the VEX/RECF split.
- Whether Technic-scale structure holds up for the heaviest mechanism the Robotics Challenge games need. Test with two or three Nezha Pro kits before committing.
- Hiwonder reply latency on a one-pin UART (scope it).
- micro:bit UART reliability at 1 Mbps for Feetech.
- Hiwonder command numbers and the Feetech mode register address, against the protocol PDFs.
- VEX IQ smart motor speed (about 120 RPM from memory).
- XRP: US price of the controller alone; size of the educator discount; whether the stock chassis has any LEGO-pitch features.
- Maqueen Plus V3: gyro and LEGO-pitch holes.
- Makeblock mBot2: hole size on its 8 mm grid.
- Powered Up angular motor prices for a Technic Hub build.
- XL330 connector type and reference half-duplex circuit (the manual page was cut off before that section).

## Sources

Read on 13 December 2026. Several figures in sections 1 and 2 (the VEX lawsuit, RECF's competitions, REV, goBILDA and AndyMark pricing) came from search results whose links were not kept; re-check those before quoting them.

- LEGO Education partnership update: https://education.lego.com/en-us/first-lego-league/partnership-update/
- FIRST community blog on the LEGO partnership: https://www.firstinspires.org/community-blog/first-lego-education-partnership-update
- FIRST K-8 Programs, 2027 and Beyond: https://www.firstinspires.org/programs/k-8
- FIRST in Alaska season updates: https://www.jedc.org/firstinalaska/9-18-2026-season-updates/
- FIRST Robotics BC, FLL future developments: https://firstroboticsbc.org/first-lego-league-future-developments/
- Team Fusion, LEGO League 2027 vs FIRST's new K-8 program: https://www.theteamfusion.com/post/lego-league-2027-vs-first-s-new-k-8-program-how-to-choose
- RECF important update: https://recf.org/important-update/
- VEX IQ: https://www.vexrobotics.com/iq
- VEX GO: https://www.vexrobotics.com/GO
- ELECFREAKS Nezha kits: https://shop.elecfreaks.com/collections/nezha-kits
- ELECFREAKS Nezha Pro kits: https://shop.elecfreaks.com/collections/nezha-pro-kits
- ELECFREAKS Smart Cutebot Pro: https://elecfreaks.com/product/elecfreaks-smart-cutebot-pro-programming-robot-car-for-micro-bit
- Hiwonder LX-16A: https://www.hiwonder.com/products/lx-16a
- Hiwonder HTD-45H: https://www.hiwonder.com/products/htd-45h
- LewanSoul/Hiwonder Bus Servo Communication Protocol: https://engineering.purdue.edu/477grp4/Team/journal/img%20-%20Juho/week6/Bus%20Servo%20Protocol.pdf
- Feetech STS3215-C044: https://openelab.com/products/feetech-sts3215-c044-servo
- Feetech STS3215-C046: https://openelab.com/products/feetech-sts3215-c046-servo
- Waveshare ST3215-HS: https://www.waveshare.com/product/st3215-hs-servo-motor.htm
- Waveshare ST3215: https://www.waveshare.com/st3215-servo.htm
- Dynamixel XL330-M288 manual: https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/
- Dynamixel XL330-M077 manual: https://emanual.robotis.com/docs/en/dxl/x/xl330-m077/
- Dynamixel XL330-M077-T store page: https://www.robotis.us/dynamixel-xl330-m077-t
- DFRobot Maqueen Plus V3: https://www.dfrobot.com/product-2935.html
- Arduino Alvik: https://store-usa.arduino.cc/products/alvik
- Arduino Alvik datasheet: https://docs.arduino.cc/resources/datasheets/AKX00066-datasheet.pdf
- Makeblock mBot2: https://stemfinity.com/collections/at-home-learning/products/makeblock-mbot2
- LEGO Technic Hub 88012: https://www.lego.com/en-us/product/technic-hub-88012
- Pybricks firmware releases: https://github.com/pybricks/pybricks-micropython
- LEGO Education Computer Science & AI kit, grades 6–8: https://education.lego.com/en-us/products/lego-education-computer-science-and-ai/45522/
- SparkFun XRP: https://sparkfun.com/xrp
- SparkFun XRP kit: https://www.sparkfun.com/experiential-robotics-platform-xrp-kit.html
- SparkFun XRP controller: https://www.sparkfun.com/products/26619
- SparkFun XRP controller hardware overview: https://docs.sparkfun.com/SparkFun_XRP_Controller/hardware_overview/
- SparkFun hobby motor with encoder (pair): https://www.sparkfun.com/products/24053
- SparkFun Optical Tracking Odometry Sensor: https://www.sparkfun.com/sparkfun-optical-tracking-odometry-sensor-paa5160e1-qwiic.html
