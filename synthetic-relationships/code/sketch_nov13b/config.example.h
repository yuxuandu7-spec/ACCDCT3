#pragma once

#include "AdafruitIO_WiFi.h"

// 你自己的 Adafruit IO 配置
#define IO_USERNAME "YOUR_ADAFRUIT_IO_USERNAME"
#define IO_KEY      "YOUR_ADAFRUIT_IO_KEY"

// ESP32 使用 2.4GHz Wi-Fi
#define WIFI_SSID   "YOUR_WIFI_NAME"
#define WIFI_PASS   "YOUR_WIFI_PASSWORD"

AdafruitIO_WiFi io(
  IO_USERNAME,
  IO_KEY,
  WIFI_SSID,
  WIFI_PASS
);

// 你的距离 Feed：上传厘米数值
#define DISTANCE_FEED_KEY "sensor-feed"

// 朋友的信息先留空，拿到后再填写
#define FRIEND_USERNAME       "FRIEND_ADAFRUIT_IO_USERNAME"
#define FRIEND_MUSCLE_FEED_KEY "muscle"

// Receive numeric muscle readings; values above 500 request vibration.

// 超声波接线：经典 HUZZAH32 Feather
constexpr int TRIG_PIN = 5;   // SCK
constexpr int ECHO_PIN = 18;  // MOSI，必须经过分压

// Motor driver control input: GPIO21.
// 这是接驱动电路的控制端，不能直接接裸马达。
constexpr int MOTOR_PIN = 21;

// 确认驱动电路安全后才改成 true
constexpr bool MOTOR_ENABLED = false;

constexpr unsigned long DISTANCE_INTERVAL_MS = 5000;
constexpr unsigned long VIBRATION_MS = 300;
constexpr unsigned long MOTOR_COOLDOWN_MS = 1000;
constexpr float MUSCLE_THRESHOLD = 500.0f;

constexpr unsigned long MUSCLE_TIMEOUT_MS = 15000;

constexpr unsigned long STATUS_INTERVAL_MS = 5000;
