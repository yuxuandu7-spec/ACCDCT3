# Synthetic Relationships
## Translating proximity and muscle activity into light and touch

**Creative Technology 3 · Kelly Du and Jessica · Project documentation**

Our project connects two electronic beings with different ways of sensing. One perceives muscle activity from a human body. The other perceives the distance between itself and a nearby object or person. Each sends its observations to the other through Adafruit IO. The muscle-sensing being expresses the other being’s distance through light, while the distance-sensing being expresses incoming muscle activity through a small vibration motor inside a paper heart.

The relationship comes from this translation: a change in one place becomes a physical response somewhere else. The heart is a tactile output, not a heartbeat sensor. Likewise, the muscle reading is a sensor value, not a measurement of emotion. We give these values meaning through the rules we agree on.

## 01 / Two different worldviews

The beings can sit beside each other for a demonstration, but their communication does not depend on sharing the same room. Each needs a working network connection. The current prototypes are stationary, with no wheels or self-propelled movement. People create changes by moving near the ultrasonic sensor or activating the muscle sensor; the motor provides vibration rather than locomotion.

Their worldviews are complementary rather than identical. The muscle sensor observes a bodily signal, while the ultrasonic sensor observes a spatial relationship. Neither device knows the other’s full environment. It only receives a number and interprets that number through a local rule.

## 02 / Communication schema

![Original communication schema: muscle sensor to vibration motor, distance sensor to light.](assets/communication-schema.jpg)

The dashed line separates the two beings. The crossing arrows represent exchanges between them, not direct wires. Wi-Fi and Adafruit IO carry the messages between the two sides.

| Sender | Processing and encoding | Network message | Receiver’s response |
| --- | --- | --- | --- |
| Distance-sensing being | Converts ultrasonic echo time to centimeters; keeps valid readings from 2–400 cm | A numeric distance published to `sensor-feed` | Partner’s light output is bright above 30 cm and dark below 30 cm, as specified in our diagram |
| Muscle-sensing being | Partner’s board reads muscle activity and publishes a numeric sensor value | A numeric value in the partner’s `muscle` Feed | Our motor is requested ON above 500 and OFF at or below 500 |

The diagram leaves the exact 30 cm light boundary unspecified. The partner’s code is not included in this archive, so the equality behavior and whether the two lights switch together must be checked on that device. The motor’s exact 500 boundary is defined in our code: 500 does not trigger vibration.

### How a message travels

**Distance → light:** object or person → HC-SR04 → ESP32 Feather → Wi-Fi → Adafruit IO distance Feed → partner’s subscribed controller → light output.

**Muscle activity → touch:** muscle sensor → partner’s controller → Wi-Fi → Adafruit IO muscle Feed → our ESP32 subscription callback → comparison with 500 → motor driver → vibration inside the heart.

Data is encoded as numeric text. For example, `36.5` represents centimeters in the distance Feed, while a muscle message such as `620` is compared with the motor threshold. These messages use different units and cannot be compared directly. Their Feed names and agreed rules provide the context needed to decode them.

## 03 / Timing, reception, and failure behavior

The distance-side sketch attempts to send one valid distance reading every five seconds while connected. It does not upload on every loop iteration. A missing echo or an out-of-range measurement is skipped rather than uploaded as a misleading zero.

Both beings can publish and subscribe during the same session; they do not follow a turn-taking protocol. On our ESP32, `io.run()` processes incoming messages between distance measurements. This is a cooperative loop, not perfectly simultaneous hardware execution: an ultrasonic read can briefly occupy the processor for up to 30 ms, and network handling also adds latency. The partner’s exact publishing interval is not established by our sketch.

On our side, a valid muscle reading above 500 requests continuous vibration until a reading at or below 500 arrives. Invalid data stops the motor. The program also requests a stop if the network disconnects or no valid muscle reading arrives for 15 seconds. It waits for new incoming messages rather than requesting the last historical muscle value at startup.

## 04 / Meaning for the participants and outsiders

For the pair, the rules form a small shared language: distance becomes brightness, and bodily activation becomes vibration. The rules are intentionally simple enough to learn through repeated interaction, but the raw numbers do not explain the relationship by themselves.

An outsider can see the lights change and may notice the paper heart moving; touching the heart makes the motor’s response easier to perceive. The network transmission itself is invisible. Without an explanation, a viewer may not know that a muscle contraction elsewhere is causing the vibration, or that the light is responding to distance rather than ambient brightness. The diagram and demonstration make that hidden connection legible.

## 05 / Making and iteration

### Iteration 1 — From an analog input to distance

We began with an analog-input sketch and changed it to work with an HC-SR04. Instead of uploading an analog reading, the board sends a short trigger pulse, measures the return pulse, and converts its duration into centimeters. The later version adds a 30 ms timeout so a missing echo does not hold up communication indefinitely.

### Iteration 2 — Getting observations onto the network

The first compile problems came from a missing `config.h` and the missing Adafruit IO library. We installed the library and separated the configuration from the main sketch. We also distinguished the display name `sensor_feed` from the actual Feed key `sensor-feed`. Distance records appearing on Adafruit IO confirmed that the distance-to-cloud part of the exchange was working during development.

### Iteration 3 — Building a two-way exchange

We added a subscription to the partner’s muscle Feed and a callback to interpret incoming readings. An early proposal used binary 0/1 messages. We changed the interface to numeric muscle values so the receiving being could decide when to react. The motor threshold began at 150 and was later raised to 500. This makes a larger incoming reading necessary to activate the motor; the number is a project setting, not a universal muscle-sensing standard.

### Iteration 4 — Making the output physical

The paper heart gives the vibration motor a visible form and a surface that can be held. Breadboard prototyping also exposed the difference between a control signal and a power connection. The HC-SR04 ECHO signal needs level reduction before reaching the ESP32, and the bare motor needs a suitable driver and flyback protection. A 2N3904 was located during development, but locating a component alone does not verify the completed driver circuit. The later operation footage records the assembled pair; it does not show enough detail to verify the final motor-driver wiring. Physical operation and code compilation remain different forms of evidence.

### Iteration 5 — Matching the diagram and the implementation

Our communication drawing establishes two thresholds: 30 cm for the partner’s light and 500 for our motor. We checked our current code against the motor rule and removed outdated comments from the published copy. The partner’s light code and its boundary behavior still need to accompany the documentation if a complete two-device source archive is required.

## 06 / Demonstration video

The demonstration shows the muscle sensor worn on a participant’s arm, the partner’s light circuit, and the distance-sensing prototype with its paper-heart output. The two beings are shown together on the table so the bodily input and the connected devices can be understood in one view.

[Watch the demonstration](assets/demo.mp4)

**Reading the demonstration:** the arm-mounted sensor supplies muscle values to the other being’s paper-heart motor; the ultrasonic sensor supplies distance values to the partner’s light. The light rule is above 30 cm = bright, below 30 cm = dark. Our motor rule is above 500 = vibrate, at or below 500 = stop. The vibration is tactile and may be difficult to see in a phone recording; this clip does not independently establish the numerical values or final motor-driver wiring. The code and schema explain the internal exchange alongside the operation footage.

## 07 / Arduino source and setup

The included source is the distance-and-vibration side, based on the current desktop Arduino project. The partner’s muscle-and-light sketch is not included.

1. Install the ESP32 board package and Adafruit IO Arduino library with its dependencies.
2. Open `code/sketch_nov13b/sketch_nov13b.ino` and select the classic Adafruit ESP32 Feather board.
3. Copy `config.example.h` to `config.h` in the same folder. Fill in your own Wi-Fi details and AIO credentials, and the partner’s Feed owner and key.
4. Use your own AIO credentials to connect; do not exchange account keys. Confirm access to the other person’s Feed.
5. Verify the ultrasonic level divider and motor driver before enabling physical output. The downloadable example starts with `MOTOR_ENABLED = false`; the inspected desktop configuration had it enabled, which is not proof of a safe or tested circuit.

| Connection / setting | Current distance-side sketch |
| --- | --- |
| HC-SR04 TRIG | GPIO5 / SCK |
| HC-SR04 ECHO | GPIO18 / MOSI, through level reduction |
| Motor driver control | GPIO21 |
| Muscle trigger | Greater than 500 |
| Muscle timeout | 15 seconds |
| Distance upload interval | 5 seconds |
| Serial monitor | 115200 baud |

Wi-Fi passwords and AIO Keys are excluded from this repository. `config.h` is ignored by Git. Only a placeholder configuration is published.

## 08 / Reflection

This project helped us separate sensing, transmitting, and understanding. A sensor produces a value; it does not decide what that value should mean to another being. Meaning appears when the other device applies a rule and turns the message into light or touch. Changing the threshold from 150 to 500 changed that relationship without changing the sensor itself.

The system also shows how mediated communication has gaps. A missing reading is not the same as zero distance, and an old muscle value is not evidence of current activity. Skipping invalid measurements and stopping on stale data make these limits part of the behavior. A next iteration could make connection status visible and add hysteresis around the thresholds to reduce rapid switching near a boundary.

## References

- [Adafruit IO: Feeds and sharing](https://learn.adafruit.com/adafruit-io-basics-feeds?view=all)
- [Adafruit HUZZAH32 ESP32 Feather](https://learn.adafruit.com/adafruit-huzzah32-esp32-feather?view=all)
- [Adafruit: transistor motor control](https://learn.adafruit.com/adafruit-arduino-lesson-13-dc-motors/transistors)

Documentation is based on our project discussion, supplied schema, development photos, and inspected distance-side source. The supplied operation video is included; the partner’s source is not part of this archive.
