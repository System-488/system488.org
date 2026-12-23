# System 488 platforms and interconnects

Working notes, 15 December 2026. Companion to `hardware-options-2026-12.md`.

This document does three things:

1. Lists the robot platforms System 488 cares about, in three groups: current, maybe-future, and full DIY.
2. Assesses how each platform exposes I2C and UART: connector, pin order, voltage.
3. Proposes a System 488 standard for I2C and UART, the adapter set that follows from it, and a cross-reference for using one ecosystem's hardware on another.

Items marked **(measure)** could not be confirmed from documentation and need a multimeter or a schematic before an adapter is built. Items marked **(from memory)** were not checked against a source on this date.

## Summary

- **Almost everything is 3.3 V.** micro:bit boards, the XRP, the Nezha family, Pololu's RP2040 robots, the Raspberry Pi and LEGO's LPF2 ports all use 3.3 V logic. That means most adapters are passive connector converters. Level shifting is only needed for classic 5 V Arduinos, the mBot2's 5 V ports, 5 V Gravity or Grove ports, and a few 5 V sensors.
- **I2C has a de facto standard: Qwiic / STEMMA QT.** JST-SH 4-pin, 1.0 mm pitch, 3.3 V, pin order GND, 3V3, SDA, SCL. The XRP, Pololu Zumo 2040 and Arduino Alvik already use it. Recommend System 488 adopt it unchanged.
- **UART has no standard.** Every vendor does something different, and several do not expose a UART connector at all. System 488 has to define one. Recommendation below: the same JST-SH 4-pin connector and power pins as Qwiic, with TX and RX in the SDA and SCL positions, 3.3 V, and a series resistor on every TX line.
- **Bus servos are a third bus**, not plain UART: one half-duplex signal wire plus servo-voltage power on a 3-pin connector. They need one dedicated adapter board.
- **Two platforms cannot be bridged passively.** SPIKE Prime's ports speak LEGO's own device protocol over UART, so they need an active bridge with a microcontroller. The mBot2's expansion bus (mBuild) is undocumented at the pin level and runs at 5 V.

## 1. Platform list

### Current

| Platform | Brain | Role |
|---|---|---|
| ELECFREAKS Cutebot | micro:bit | Entry robot, no encoders |
| ELECFREAKS Smart Cutebot Pro | micro:bit | Entry robot with encoder motors and PID |
| ELECFREAKS Nezha, Nezha Pro, Nezha ESP32 | micro:bit, or ESP32-S3 on the Nezha ESP32 | Building-system controller with RJ11 ports |
| SparkFun XRP | RP2350 (RP2040 on the beta board) | Top-tier controller in a printed System 488 body |
| LEGO SPIKE Prime | LEGO hub | LEGO-native; discontinued, used only |

### Maybe-future

| Platform | Status | What it needs |
|---|---|---|
| DFRobot Maqueen Plus V3 | Definite contender | LEGO-pitch adapter plate; Gravity-to-Qwiic adapter; confirm no gyro |
| Makeblock mBot2 | Contender if adapters are made | Mechanical adapters for its M4, 8 mm grid; electrical bridging is harder (section 2) |
| Pololu 3pi+ 2040 | Contender | Mounting solution; it is a sealed 9.7 cm disc with 0.1" headers |

### Full DIY

The builder assembles the control system from parts and prints the rest.

- **Motors:** TT encoder gearmotors, JGB37-520 ("520") encoder gearmotors, and similar Hall-encoder DC motors; serial bus servos for mechanisms and, in a fast ratio, for wheels.
- **Controllers:** RP2040 or RP2350 boards (Pico, Pico 2), Raspberry Pi, Arduino, ESP32.
- **Everything else:** the builder's own buses, motor drivers and sensors. This is the tier where a connector standard matters most, because nothing is decided for you.

## 2. How each platform exposes I2C and UART

### Reference: the hobby connector families

| System | Connector | Pin order | Voltage | Buses carried |
|---|---|---|---|---|
| Qwiic (SparkFun) / STEMMA QT (Adafruit) | JST-SH 4-pin, 1.0 mm | GND, 3V3, SDA, SCL | 3.3 V (Qwiic strictly; STEMMA QT devices tolerate 3–5 V) | I2C only |
| Grove (Seeed) | HY2.0 4-pin, 2.0 mm | Pin 1 SCL, 2 SDA, 3 VCC, 4 GND for I2C. UART ports use GND, VCC, RX, TX | 3.3 V or 5 V depending on host | I2C, UART, digital, analog on the same connector |
| STEMMA (Adafruit) | JST-PH 4-pin, 2.0 mm | Same order as Grove | 3–5 V | I2C |
| Gravity (DFRobot) | JST-PH 4-pin (I2C, UART) and 3-pin (digital, analog), 2.0 mm | Same housing as STEMMA but the power pair and signal pair are in different positions | 3.3 V or 5 V depending on port | I2C, UART, digital, analog |
| PlanetX (ELECFREAKS) | RJ11 4P4C | **(measure)** | 3.3 V | I2C, digital, analog |
| GVS header | 0.1" (2.54 mm) 3-pin | Ground, voltage, signal | Host dependent | Digital, analog, servo PWM |

Two traps:

- Grove and STEMMA cables interchange. Gravity uses the same JST-PH housing with a different pin arrangement, so a STEMMA or Grove-to-PH cable plugged into a Gravity port puts power on the wrong pins.
- Grove and Gravity both reuse the 4-pin connector for non-I2C signals. A connector that fits tells you nothing about the bus.

### Platform by platform

| Platform | I2C | UART | Logic level | Power on the port |
|---|---|---|---|---|
| Cutebot | "IIC port" on micro:bit P19/P20, pin header | No dedicated port. micro:bit serial can be redirected to P1/P2, which are on GVS headers | 3.3 V | Board runs on 3.5–5 V; port voltage **(measure)** |
| Smart Cutebot Pro | 2 I2C ports, pin headers | No dedicated port. 4 GPIO headers can carry redirected micro:bit serial | 3.3 V on IO ports | IO ports 3.3 V; servo ports at battery voltage (3.3–4.2 V) |
| Nezha / Nezha Pro | Some of the 8 RJ11 sensor ports are I2C (blue label) | No dedicated port. The IO ports (yellow/red label) each carry micro:bit pins, so redirected serial is possible **(measure which pins)** | 3.3 V | RJ11 output 3.3 V, 1.0 A max |
| Nezha ESP32 | 8 keyed RJ11 sensor ports, PlanetX-compatible | Not documented | 3.3 V presumed (ESP32-S3) **(measure)** | **(measure)** |
| SparkFun XRP | 2 Qwiic connectors: Qwiic 0 on GPIO4/5, Qwiic 1 on GPIO38/39. 2.2 kΩ pull-ups to 3.3 V | No labelled UART port. Available on the 2×20 expansion headers; see note below | 3.3 V | Qwiic 3.3 V; servo headers 5 V; battery input 4.8–11 V |
| SPIKE Prime | None exposed | Each of the 6 LPF2 ports is a UART, but it speaks LEGO's device protocol | 3.3 V | 3.3 V device supply; motor pins at battery voltage |
| Maqueen Plus V3 | Gravity PH2.0 4-pin ports. The laser sensor's port is labelled I2C/UART | Same Gravity port can be UART | micro:bit side is 3.3 V; board offers 3.3–5 V supply **(measure each port)** | Earlier Maqueen Plus V2 had two 3.3 V I2C ports and one 5 V I2C port; V3 split **(measure)** |
| mBot2 | None documented | The mBuild port is a 5 V, 4-pin daisy-chain serial bus, pinout and protocol **(measure / not found)** | Ports supply 5 V; signal level **(measure)** | 5 V |
| Pololu 3pi+ 2040 | I2C0 on GP4 (SDA) and GP5 (SCL), on the mid expansion header, 10 kΩ pull-ups to 3.3 V | UART0 on GP28 (TX) / GP29 (RX), or GP0/GP1 if the OLED is removed | 3.3 V, **not 5 V tolerant** | 3.3 V |
| Pololu Zumo 2040 | Same pins, plus a JST-SH connector with Qwiic pinout | On expansion headers | 3.3 V, not 5 V tolerant | 3.3 V |
| REV Expansion Hub | 4 buses on JST-PH 4-pin | 2 on JST-PH 3-pin (debug only); RS485 on JST-PH 3-pin | 3.3 V | 3.3 V |
| Raspberry Pi | 40-pin header | 40-pin header | 3.3 V, not 5 V tolerant | 3.3 V and 5 V rails |
| Pico / Pico 2 | Any of several pin pairs | Any of several pin pairs | 3.3 V, not 5 V tolerant | 3.3 V |
| Arduino Uno-class | Header | Header | **5 V** | 5 V |

Notes:

- **Vendors with their own bus notion:** ELECFREAKS (PlanetX on RJ11), DFRobot (Gravity), Makeblock (mBuild), LEGO (LPF2), SparkFun (Qwiic), REV (JST-PH per bus). Cutebot and the Pololu 3pi+ just give you header pins.
- **XRP UART on the Qwiic 0 connector (from memory).** On the RP2040 and RP2350, GPIO4 and GPIO5 can be assigned to UART1 TX and RX instead of I2C0 SDA and SCL. That would make Qwiic 0 usable as a 3.3 V UART port with no hardware change. The Pololu 3pi+ and Zumo 2040 put their I2C on the same two pins, so the same trick applies. Confirm against the pin function table before relying on it.
- **micro:bit serial.** The micro:bit has one hardware UART, shared with USB serial. Redirecting it to edge-connector pins gives a 3.3 V UART on whatever port carries those pins, at the cost of the USB console while it runs.
- **LPF2 pinout.** Six contacts at 1.27 mm pitch in a LEGO-proprietary plug: M1 and M2 (motor power, PWM, battery voltage), GND, VCC (3.3 V), ID1 (hub to device), ID2 (device to hub). Smart devices use ID1/ID2 as a serial link; hub port speed is 115 kbaud.

## 3. The proposed System 488 standard

### I2C: adopt Qwiic unchanged

- JST-SH 4-pin, 1.0 mm pitch.
- Pin order GND, 3V3, SDA, SCL.
- 3.3 V only, for power and logic.
- Pull-ups live on the controller.

Reasons: it is already on the top-tier controller (XRP), on Pololu's Zumo 2040 and the Arduino Alvik; cables and hundreds of sensors are off the shelf; and it is the choice already noted for System 488.

The known weakness is the connector's size. JST-SH is small and fiddly for younger students. For that age band the practical answer is to keep the native connector on the robot (RJ11 on Nezha, headers on Cutebot) and adapt at the device end.

### UART: define "S488 UART" on the same connector

No hobby standard exists, so this is a choice. Recommended:

| Pin | Qwiic | S488 UART |
|---|---|---|
| 1 | GND | GND |
| 2 | 3V3 | 3V3 |
| 3 | SDA | Controller TX (device RX) |
| 4 | SCL | Controller RX (device TX) |

- 3.3 V logic and power.
- Every adapter and every controller-side port puts a 330 Ω series resistor on its TX line.
- UART cables and ports are marked differently from I2C ones (a colour, or a printed label on the part).

Why this and not a separate connector:

- One cable type and one PCB footprint for both buses.
- On RP2040/RP2350 controllers the same two pins serve either bus, so a Qwiic port becomes a UART port in software.
- Mis-plugging is survivable. Both buses idle high at 3.3 V. The series resistor limits current if a push-pull TX ever fights an I2C device pulling the line low.

The alternative is Grove's HY2.0 connector, which already has a UART convention (GND, VCC, RX, TX) and is physically more robust. Its drawbacks: Grove ports can be 5 V, the TX/RX direction is ambiguous between vendors, and it adds a second cable family. If the small connector proves too fragile in class use, Grove is the fallback.

### Bus servos: a third bus with its own adapter

Hiwonder and Feetech bus servos use a 3-pin connector carrying ground, servo power (6–12.6 V depending on model) and one half-duplex TTL signal. They cannot plug into an S488 UART port directly because:

- TX and RX must be merged onto one wire and TX released while the servo replies.
- Servo power is far above 3.3 V and must come from its own supply.

One small board covers this (adapter U5 below).

### Level shifting rule

Shift only when one side is 5 V. That means: classic Arduinos, the mBot2's ports, 5 V Gravity or Grove ports, and any sensor that requires 5 V.

- **I2C:** a two-MOSFET (BSS138) bidirectional shifter with pull-ups on both sides, or a dedicated part such as the PCA9306.
- **UART:** 5 V into a 3.3 V RX pin needs a divider or a buffer. 3.3 V TX into a 5 V RX pin usually works directly; confirm against the 5 V part's input-high threshold.
- **Encoders:** Hall encoders on TT and 520 motors accept 3.3–5 V supply and output at their supply level. Power them from 3.3 V when the controller is 3.3 V and no shifter is needed.

## 4. The adapter set

Passive adapters are connector converters only. Active ones include level shifting or bus conversion.

### I2C adapters (System 488 side is Qwiic)

| ID | Far side | For | Type | Source |
|---|---|---|---|---|
| I1 | 0.1" 4-pin header | Cutebot, Cutebot Pro, 3pi+ 2040, Raspberry Pi, Pico | Passive | Buy: Qwiic-to-header cables exist in male and female versions |
| I2 | RJ11 4P4C | Nezha, Nezha Pro, Nezha ESP32, PlanetX sensors | Passive | Make. ELECFREAKS sells a PlanetX GPIO adapter that breaks RJ11 out to pins, which works as a stopgap with I1 |
| I3 | Grove HY2.0 | Grove sensors and 3.3 V Grove hosts | Passive | Buy: Qwiic-to-Grove cables exist |
| I4 | Gravity JST-PH 4-pin | Maqueen Plus V3, Gravity sensors | Passive at a 3.3 V port | Make, or re-pin a cable. Do not use a STEMMA/Grove-order cable |
| I5 | REV JST-PH 4-pin | REV Expansion and Control Hubs | Passive | Make; REV pin order **(measure)** |
| I6 | 5 V I2C (header, Grove or Gravity) | Arduino Uno-class, 5 V sensor ports | Active: level shifter | Buy a level-shifter breakout or make |

### UART adapters (System 488 side is S488 UART)

| ID | Far side | For | Type | Source |
|---|---|---|---|---|
| U1 | 0.1" header | Cutebot and Cutebot Pro GPIO headers, 3pi+ 2040, Pi, Pico | Passive, with TX resistor | Make or adapt an I1 cable |
| U2 | RJ11 4P4C | Nezha IO ports | Passive, with TX resistor | Make; same board as I2 if the pin mapping allows |
| U3 | Grove HY2.0 UART | Grove UART devices | Passive | Make; check TX/RX direction per device |
| U4 | Gravity JST-PH 4-pin UART | Maqueen Plus V3's I2C/UART port, Gravity UART devices | Passive at 3.3 V | Make |
| U5 | 3-pin bus-servo connector | Hiwonder and Feetech bus servos | Active: half-duplex merge, plus servo power input | Make. Two or three servo-bus outputs, a battery input, common ground. A tri-state buffer with a direction pin is the reliable circuit; a series resistor alone works at 115200 baud |
| U6 | 5 V UART | Arduino Uno-class, 5 V serial devices | Active: level shifter | Buy or make |
| U7 | LEGO LPF2 | SPIKE Prime hub ports | Active: microcontroller bridge | A passive adapter is not enough, because the hub expects LEGO's device protocol. Community bridge boards for this exist (from memory); evaluate before designing one |

### Motor connector adapters

Encoder motors come with 6-pin connectors in at least two sizes and several pin orders.

| Motor | Connector | Pin order |
|---|---|---|
| XRP motor (DG01D-E, TT form) | 6-pin JST-SH | **(measure)**; SparkFun's N20 with the same cable has pin 5 motor −, pin 6 motor + |
| Pololu micro metal gearmotor encoders | 6-pin JST-SH | Pins 5 and 6 are the motor leads |
| Generic TT and 520 encoder motors | 6-pin PH2.0, sometimes XH2.54 | One vendor: M1, GND, C2, C1, VCC, M2. **Varies by vendor** |

One adapter is worth making: 6-pin JST-SH (XRP order) to 6-pin PH2.0, so 520 motors can run from an XRP-style controller. The XRP's drivers and its 4.8–11 V input limit must suit the motor: 12 V 520 motors will run slow, and stall current needs checking against the DRV8411A.

For 520 motors at full voltage, use a separate driver board. Hiwonder's 4-channel encoder motor driver is the reference part: I2C at address 0x34, 5–15 V supply, closed-loop speed control, supports TT, N20, 520 and 310 motors. Its I2C header's 5 V pin is an input, not an output. Its I2C logic level is **(measure)**; if it is 3.3 V-compatible it connects with adapter I1.

## 5. Cross-reference: using one ecosystem's hardware on another

Rows are the device you have. Columns are the robot you want to put it on. Cells name the adapter from section 4. "Native" means it plugs straight in.

| Device | Cutebot / Cutebot Pro | Nezha family | XRP | Maqueen Plus V3 | 3pi+ 2040 | mBot2 | SPIKE Prime | DIY Pico / Pi |
|---|---|---|---|---|---|---|---|---|
| Qwiic I2C sensor (IMU, OTOS, distance) | I1 | I2 | Native | I4 | I1 | No I2C port found | U7 bridge | I1 |
| PlanetX I2C sensor (RJ11) | I2 + I1 | Native | I2 | I2 + I4 | I2 + I1 | No | U7 bridge | I2 + I1 |
| PlanetX digital/analog sensor (RJ11) | RJ11 breakout to GVS header | Native | RJ11 breakout to expansion header | RJ11 breakout to GPIO | RJ11 breakout to header | 3-pin port, 5 V: check sensor rating | No | RJ11 breakout |
| Gravity I2C sensor | I4 + I1 | I4 + I2 | I4 | Native | I4 + I1 | No | U7 bridge | I4 + I1 |
| Grove I2C sensor | I3 + I1 | I3 + I2 | I3 | I3 + I4 | I3 + I1 | No | U7 bridge | I3 + I1 |
| 5 V-only I2C sensor | I6 | I6 + I2 | I6 | Native on a 5 V port, else I6 | I6 | No | No | I6 |
| Bus servo (Feetech, Hiwonder) | U1 + U5 | U2 + U5 | U5 | U4 + U5 | U1 + U5 | No | No | U5 |
| UART device, 3.3 V (GPS, camera module, second controller) | U1 | U2 | Native on S488 UART | U4 | U1 | No | U7 bridge | U1 |
| Hiwonder 4-channel motor driver (I2C) | I1 | I2 | I1 | I4 | I1 | No | No | I1 |
| TT or 520 encoder motor | Via a motor driver board | Via a motor driver board | Motor adapter, or a driver board | Via a driver board | Via a driver board | TT only, on its DC ports, no encoder | No | Via a driver board |
| LEGO Powered Up motor or sensor | No | No | Bridge or a LEGO-port HAT | No | No | No | Native | Raspberry Pi Build HAT |

Reading the table:

- **XRP and the DIY tier are the easy hosts.** Nearly every cell is one passive adapter.
- **micro:bit robots are workable** but limited by the single hardware UART.
- **mBot2 is closed electrically.** Nothing found exposes I2C or a documented UART. Its 3-pin ports give 5 V digital IO, which Makeblock says suits Arduino-style modules and may not suit 3.3 V micro:bit sensors. Treat it as a mechanical-adapter platform until the mBuild bus is characterised.
- **SPIKE Prime is closed by protocol.** Everything goes through an active bridge.

### Software is a separate problem

An adapter makes the electrical connection. The device still needs a driver in the host's language:

- A PlanetX sensor on an XRP needs a MicroPython driver; ELECFREAKS publishes MakeCode extensions, not necessarily MicroPython for other boards.
- A Qwiic sensor on a micro:bit needs a MakeCode extension or MicroPython driver.
- Bus servos need a protocol driver on every host.

Each cross-reference cell that System 488 claims to support should link to a tested driver, not just an adapter.

## 6. What to measure before making boards

1. **Cutebot and Cutebot Pro:** pin order on the I2C headers and GPIO headers; whether the header pitch is 0.1" or PH2.0 on the current revision; port supply voltage on the basic Cutebot.
2. **Nezha, Nezha Pro, Nezha ESP32:** contact order of the RJ11 4P4C ports; which micro:bit pins each IO port carries; logic and supply voltage on the Nezha ESP32; how the Nezha Pro's smart motors communicate on their RJ11 ports.
3. **XRP:** motor connector pin order and encoder supply voltage; confirm GPIO4/5 can be switched to UART1.
4. **Maqueen Plus V3:** number of I2C ports and the voltage on each; pin order of the I2C/UART Gravity port.
5. **mBot2:** mBuild port pinout, voltage and protocol; signal level on the 3-pin ports.
6. **Pololu 3pi+ 2040:** confirm there is no JST-SH connector on the 3pi+ (the Zumo 2040 has one).
7. **Hiwonder 4-channel motor driver:** I2C logic level.
8. **REV hubs:** I2C connector pin order.
9. **520 motors:** pin order on the specific motors purchased.

## 7. A card-slot standard: the micro:bit edge connector

The idea: standardize the brain socket, not just the peripheral ports. Any controller that presents a micro:bit edge connector can drop into any System 488 robot that has the slot.

### Why it is attractive

- **It is already the de facto slot for the entry and mid tiers.** Cutebot, Cutebot Pro, Nezha, Nezha Pro and the Maqueen Plus V3 are all micro:bit carriers.
- **Other brains already exist in the form factor:**

| Card | Processor | Notes |
|---|---|---|
| BBC micro:bit V2 | nRF52833 | The reference. MakeCode and MicroPython |
| ELECFREAKS Pico:ed V2 | RP2040 | $14.90 list; no wireless; 2 I2C, 2 SPI, 2 UART; CircuitPython, MicroPython, C++ |
| DFRobot UNIHIKER K10 | ESP32-S3 | $28.90; screen, camera, microphones, Wi-Fi; edge has 15 digital IO, 1 I2C, 3 ring GPIO; 51.6 × 83 mm, so taller than a micro:bit |
| Adafruit CLUE | nRF52840 | Screen and sensors; CircuitPython |
| ESP32 clones | ESP32 | Banana Pi BPI:bit, Elecrow Mbits, Wappsto:bit |

- **Adapter cards exist for bare boards.** WKD Labs' PicoBit and The Bubbleworks' adapters carry a Raspberry Pi Pico or an Arduino Nano RP2040 Connect on a micro:bit-pinned edge card.
- **The connector is cheap and standard:** an 80-way, 1.27 mm card-edge socket, with only the front row of contacts carrying signals.
- **Everything is 3.3 V**, consistent with the rest of this document.

### What it does not solve

- **Software does not follow the card.** A Cutebot Pro's MakeCode extension is micro:bit-only. A Pico or ESP32 card needs its own MicroPython or CircuitPython driver for each carrier. One early review of the Pico:ed found it would not work with most micro:bit accessories for this reason; a later hands-on test replaced a micro:bit successfully using CircuitPython. Carriers that are driven over I2C are the easy case, because any card can speak I2C on the same two pins.
- **Pin roles are only partly fixed.** I2C on P19/P20 is universal. Which pins are free for UART or extra GPIO differs by carrier, and on a real micro:bit several edge pins are shared with the LED matrix and buttons.
- **Power is 3.3 V only, and limited.** The edge has a 3V pad and ground: no 5 V and no battery voltage. A micro:bit can supply about 90 mA out through the edge; in a robot the carrier powers the card instead. The slot standard has to state the direction and a current budget.
- **A Raspberry Pi cannot be a card.** It needs 5 V at far more current than the edge carries. A Pi fits as an upstream computer talking to the card over UART, I2C or USB, which is the same split the Romi and XRP use.
- **A classic 5 V Arduino cannot be a card either.** 3.3 V Arduino-family boards can, through an adapter.
- **Retention.** A card edge is held by friction. Robots that collide need a clip or a printed retainer.
- **Card height varies.** The UNIHIKER K10 is about twice as tall as a micro:bit and may foul parts on some carriers.
- **The XRP is outside this standard.** It uses Pico-style headers, not an edge slot.

### Recommendation

Adopt the micro:bit edge connector as the System 488 brain slot for the entry and mid tiers, with a written profile on top of the BBC pinout:

1. **Power:** the carrier supplies 3.3 V to the card on the 3V pad; state a minimum current the carrier must provide.
2. **I2C:** P19 (SCL) and P20 (SDA), pull-ups on the carrier.
3. **UART:** two named pins, chosen after surveying which are free on Cutebot Pro, Nezha Pro and Maqueen Plus V3.
4. **Reserved pins:** a short list every card must leave to the carrier, and a list every carrier must leave free.
5. **Retention:** a hole pattern for a printed card clip on the 8 mm grid.

Two pieces of hardware follow from that:

- **A card adapter** for bare controllers (Pico, Pico 2, ESP32 dev boards). Buy the existing Pico adapters first and test them on the Cutebot Pro and Nezha before designing one.
- **A slot hub**: an edge socket on a System 488 mounting plate with Qwiic, S488 UART, servo headers and a battery input. This is the board that lets a DIY builder start from any card. Edge-connector breakout boards already exist and can serve as the first prototype.

The top tier keeps its own form factor. An XRP-based robot and a slot-based robot share peripherals through the Qwiic and S488 UART adapters in section 4, not through the brain socket.

### To check

- Which micro:bit pins Cutebot Pro, Nezha Pro and Maqueen Plus V3 each use internally, to pick the UART pins and the reserved list.
- Whether each carrier's motors and sensors are driven over I2C (portable to any card) or by direct pin control.
- Whether the Pico:ed, the PicoBit and the UNIHIKER K10 physically seat in each carrier.
- Current the Cutebot Pro and Nezha supply on the 3V pad.

## Sources

Read on 15 December 2026.

- micro:bit edge connector and pinout: https://tech.microbit.org/hardware/edgeconnector/
- micro:bit, making accessories: https://tech.microbit.org/accessories/making-accessories
- micro:bit pins (3V pad as input or output): https://makecode.microbit.org/device/pins
- micro:bit quick start (90 mA via edge connector): https://www.electronicsdatasheets.com/datasheet/BBC%20microbit%20Quick%20Start%20Guide.pdf
- ELECFREAKS Pico:ed V2: https://shop.elecfreaks.com/products/elecfreaks-pico-ed-v2
- Tom's Hardware Pico:ed review: https://www.tomshardware.com/reviews/elecfreaks-picoed-review-rp2040-in-a-microbit-form-factor
- CNX Software, Pico:ed V2 as a micro:bit replacement: https://www.cnx-software.com/2023/04/14/review-picoed-v2-board-replacement-for-bbc-microbit/
- DFRobot UNIHIKER K10 wiki: https://wiki.dfrobot.com/dfr0992-en/
- DFRobot UNIHIKER K10 edge connector summary: https://electronics-lab.com/unihiker-k10-ai-learning-board-features-esp32-s3-xtensa-lx7-for-tinyml-image-detection-and-voice-recognition
- WKD Labs PicoBit: https://www.tindie.com/products/wkdlabs/picobit/
- The Bubbleworks Pico and Nano RP2040 Connect adapters: https://www.hackster.io/news/the-bubbleworks-gets-your-raspberry-pi-pico-arduino-nano-rp2040-connect-talking-to-micro-bit-gear-6ba9e29398f6
- Adafruit CLUE and the micro:bit edge: https://hackaday.com/2020/02/24/new-part-day-ooh-the-things-you-can-do-with-a-clue
- ESP32 micro:bit-style boards: https://www.cnx-software.com/tag/bbc/page/2/

- ELECFREAKS Cutebot Pro specifications: https://wiki.elecfreaks.com/en/microbit/microbit-smart-car/microbit-smart-cutebot-pro/specifications
- ELECFREAKS Cutebot Pro function modules: https://wiki.elecfreaks.com/en/microbit/microbit-smart-car/microbit-smart-cutebot-pro/introduction-to-the-function-modules
- ELECFREAKS Cutebot introduction: https://wiki.elecfreaks.com/en/microbit/microbit-smart-car/microbit-smart-cutebot/cutebot_car
- ELECFREAKS Nezha Pro breakout board: https://wiki.elecfreaks.com/en/microbit/planetx-series/expansion-board/nezha-v2
- ELECFREAKS Nezha ESP32: https://shop.elecfreaks.com/products/elecfreaks-nezha-esp32
- ELECFREAKS PlanetX GPIO adapter: https://wro-learn.org/en_us/wiki/gpio-connector
- ELECFREAKS PlanetX RFID sensor (RJ11 4P4C, 3.3 V): https://github.com/elecfreaks/learn-en/blob/master/microbitplanetX/Plant_X_EF05047.md
- SparkFun XRP controller hardware overview: https://docs.sparkfun.com/SparkFun_XRP_Controller/hardware_overview/
- SparkFun XRP controller product page: https://www.sparkfun.com/products/26619
- SparkFun N20 motor with encoder datasheet: https://cdn.sparkfun.com/assets/a/3/9/9/9/28633_datasheet_N20_Motor_With_Encoder_and_Cable_pair.pdf
- Powered Up / LPF2 connector: https://philohome.com/wedo2reverse/connect.htm
- LEGO SPIKE Essential hub fact sheet (port speed): https://education.lego.com/v3/assets/blt293eea581807678a/blt8a69ecd244fee569/60fe864661f38746a5778f86/LE_SPIKE_Essential_Tech_fact_sheet_Small_Hub_45609_2HY21_Digital.pdf
- EV3/SPIKE sensor adapter notes (3.3 V): https://github.com/a10036gt/EV3-SPIKE_Sensor_Adapter-Staff
- DFRobot Maqueen Plus V3 wiki: https://wiki.dfrobot.com/SKU_MBT0050_Maqueen_Plus_V3
- DFRobot Maqueen Plus V3 product page: https://www.dfrobot.com/product-2939.html
- DFRobot Maqueen Plus V2 datasheet (port voltages): https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/MBT0021-EN_Web.pdf
- Makeblock mBot2 Shield: https://support.makeblock.com/hc/en-us/articles/12739821665687
- Makeblock Pocket Shield operation guide (5 V output): https://support.makeblock.com/hc/en-us/articles/24278329422999-Pocket-Shield-Operation-Guide
- Makeblock CyberPi electronic characteristics: https://education.makeblock.com/help/cyberpi-series-electronic-characteristics/
- Makeblock mBuild science sensor (5 V): https://www.berrybase.de/en/makeblock-mbuild-science-sensor-module-v1.0-mbuild-compatible-multiple-sensor-4-pin-port
- Pololu 3pi+ 2040 user's guide, adding electronics: https://www.pololu.com/docs/0J86/6.10
- Pololu 3pi+ 2040 control board specs: https://pololu.com/product/5006/specs
- Pololu Zumo 2040 expansion headers and connectors: https://www.pololu.com/docs/0J87/6.9
- Pololu JST-SH encoder cable: https://www.pololu.com/product/4769
- REV Expansion Hub specifications: https://www.revrobotics.com/content/docs/REV-31-1153-GS.pdf
- Adafruit STEMMA and STEMMA QT comparison: https://learn.adafruit.com/introducing-adafruit-stemma-qt/stemma-qt-comparison
- Tom's Hardware, Stemma vs Qwiic vs Grove: https://tomshardware.com/features/stemma-vs-qwiic-vs-grove-connectors
- Core Electronics forum, I2C connector standards table: https://forum.core-electronics.com.au/t/i2c-connector-standards-confusion/24419
- Bus Pirate connector adapter reference: https://docs.buspirate.com/docs/overview/qwiic-stemma-breakout-garden-grove-adapter/
- DroneBot Workshop, no-solder prototyping (Qwiic summary): https://dronebotworkshop.com/no-solder-prototyping/
- Grove port I2C and UART pin order example: https://ai-vision-advanced-docs.readthedocs.io/en/latest/docs/AIVisionAdvanced/05CommunicationProtocol/01CommunicationProtocol.html
- JGB37-520 encoder motor wiring: https://rcdrone.top/products/jgb37-520-dc-gear-motor-with-encoder
- CHR-GM37-520 terminal order: https://rcdrone.top/ar/products/chihai-chr-gm37-520-abhl-11ppr-hall-encoder-dc-gear-motor
- Hiwonder 4-channel encoder motor driver: https://www.hiwonder.com/products/4-channel-encoder-motor-driver
- PX4 documentation for the Hiwonder driver: https://docs.px4.io/main/en/peripherals/hiwonder_emm
- Hiwonder driver reseller listing (5–15 V): https://openelab.io/products/hiwonder-4-channel-encoder-motor
- M5Stack Unit 4EncoderMotor: https://docs.m5stack.com/en/products/sku/U233
