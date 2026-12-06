# Synthetic Relationships

## Our project

We made two devices that send sensor readings to each other through Adafruit IO. Jessica’s device has a muscle sensor worn on the arm and two small lights. My device has an ultrasonic distance sensor and a small vibration motor inside a paper heart.

The muscle sensor controls the heart on my side. My distance sensor controls the lights on Jessica’s side. We wanted each device to react to something happening at the other device, rather than just respond to its own sensor.

## How it works

On my side, an HC-SR04 sensor measures the distance to a hand or object. It sends out a short ultrasonic pulse and measures how long the echo takes to come back. The ESP32 Feather converts that time into centimeters and sends the reading to my Adafruit IO Feed every five seconds while connected.

Jessica’s device receives that distance reading. Following our diagram, the lights are bright when the distance is above 30 cm and dark when it is below 30 cm. The diagram does not define what happens at exactly 30 cm.

At the same time, Jessica’s board sends readings from her muscle sensor to her own Feed. My board receives those values. When a reading is above 500, the program turns the motor on. When it is 500 or below, it turns the motor off. The heart holds the motor, so the response can be felt as vibration.

The two devices send numbers as text. For example, 36.5 in the distance Feed means 36.5 cm. A value of 620 in the muscle Feed is a muscle sensor reading, not a distance. Each board knows which Feed it is reading and uses the rule we set for that input.

## Communication diagram

![Muscle sensor readings go to the other device’s vibration motor. Distance readings go to the partner’s lights.](assets/communication-schema.jpg)

The left side is Jessica’s muscle sensor and lights. The right side is my distance sensor and motor. The arrows cross because each sensor affects the output on the other side. The connection between the devices is through Wi-Fi and Adafruit IO, not a wire between the two breadboards.

Distance sensor → my ESP32 → Adafruit IO → Jessica’s board → lights.

Muscle sensor → Jessica’s board → Adafruit IO → my ESP32 → motor driver → vibration motor.

## Where and when they communicate

We put both devices on the same table for the demonstration. They do not need to be next to each other to exchange data, as long as both have an internet connection.

The devices sense different things. The muscle sensor picks up activity from a person’s arm. The distance sensor measures how close a person or object is. Neither device gets a full picture of what is happening on the other side; it only receives the sensor reading.

The breadboards stay in place. A person wears the muscle sensor, and someone moves a hand or object near the distance sensor. Neither device can move itself around. The motor makes the heart vibrate, but it does not move the device from place to place.

The devices do not take turns sending and receiving. My board checks for incoming muscle data while also sending distance readings at five-second intervals. Jessica’s board sends according to its own program. This gives us repeated updates, with some delay between an action and the response.

We also added a timeout. If my board disconnects or goes 15 seconds without a valid muscle reading, it stops the motor. If the ultrasonic sensor gets no echo or a reading outside 2–400 cm, it skips that reading instead of sending a zero.

## Making process

We first worked on reading the distance sensor. The starting example used an analog input, so we replaced that part with the trigger and echo code for the HC-SR04. Once the distance appeared in the serial monitor, we worked on sending it to Adafruit IO.

This took a few attempts. The project was missing config.h, and the Adafruit IO library was not installed. After adding both, we separated the account and Wi-Fi settings from the main program. We also corrected the Feed key: the website shows the name sensor_feed, but the code needs sensor-feed. Seeing distance readings appear on the website helped us check that this part was working.

Next, we added the code to receive Jessica’s muscle readings. We first considered sending 0 and 1, then decided to send the muscle values and set the threshold on my board. We started with 150 and later changed it to 500, so it takes a higher reading to turn the motor on.

We put the motor inside a red paper heart. This gave the vibration a place to be felt and made the output easier to identify. Working on the wiring also brought up two issues: the ultrasonic ECHO signal needs to be reduced before it reaches the ESP32, and the motor needs a driver and a protective diode. The video does not show the final wiring closely enough to check those connections.

We then set the devices up together and recorded the interaction. The final rule is simple: distance changes the lights on one side, and muscle activity changes the heart on the other.

## Final demonstration

These two recordings show the muscle sensor on the arm and both devices on the table. The first gives a closer view of the sensor and setup. The second shows more of the participants and the space around the devices. The lights are easier to see on camera than the motor’s vibration, which is easier to notice by touching the heart.

Demonstration video: 17-second close view.

Demonstration video: 13-second wider view.

## What we learned

The main part of this project was getting the two sides to agree on what a reading should do. Sending a number was only one step. We also had to choose the Feed, decide how often to send data, and set the response thresholds. Changing the motor threshold from 150 to 500 changed when the heart responded without changing the sensor itself.

Someone watching can see the lights and feel the vibration, but the connection between them is not obvious at first. The diagram explains it: a muscle action on one side affects the heart on the other, and a change in distance comes back as light. That is the relationship we built between the two devices.
