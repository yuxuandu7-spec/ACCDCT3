#include "config.h"

#include <stdlib.h>
#include <math.h>
#include <ctype.h>

// 上传你的距离
AdafruitIO_Feed *distanceFeed =
  io.feed(DISTANCE_FEED_KEY);

// 接收朋友的肌肉数据
AdafruitIO_Feed *muscleFeed = nullptr;

unsigned long lastDistanceTime = 0;
unsigned long lastStatusTime = 0;
unsigned long lastMuscleReceived = 0;

bool motorRunning = false;


// ===== 关闭马达 =====
void stopMotor() {
  if (MOTOR_ENABLED) {
    digitalWrite(MOTOR_PIN, LOW);
  }

  motorRunning = false;
}


// ===== 接收朋友的肌肉数据 =====
void handleMuscle(AdafruitIO_Data *data) {
  const char *text = data->value();

  if (text == nullptr) {
    stopMotor();
    return;
  }

  char *end = nullptr;
  const float muscleValue = strtof(text, &end);

  // 没有读到有效数字
  if (end == text) {
    stopMotor();
    Serial.println("Invalid muscle data; motor stopped.");
    return;
  }

  // 允许数字末尾有空白字符
  while (*end != '\0' &&
         isspace(static_cast<unsigned char>(*end))) {
    end++;
  }

  // 拒绝异常数值或带其他文字的数据
  if (*end != '\0' || !isfinite(muscleValue)) {
    stopMotor();
    Serial.println("Invalid muscle data; motor stopped.");
    return;
  }

  lastMuscleReceived = millis();

  Serial.print("Friend muscle: ");
  Serial.println(muscleValue);

  if (!MOTOR_ENABLED) {
    stopMotor();
    Serial.println("Motor disabled: verify driver circuit first.");
    return;
  }

  // Vibrate above the configured threshold (500); otherwise stop.
  if (muscleValue > MUSCLE_THRESHOLD) {
    digitalWrite(MOTOR_PIN, HIGH);
    motorRunning = true;
    Serial.println("Motor ON");
  } else {
    stopMotor();
    Serial.println("Motor OFF");
  }
}


// ===== 检查断线或数据超时 =====
void updateMotor() {
  if (!motorRunning) return;

  const bool disconnected =
    io.status() < AIO_CONNECTED;

  const bool timedOut =
    millis() - lastMuscleReceived >= MUSCLE_TIMEOUT_MS;

  if (disconnected || timedOut) {
    stopMotor();
    Serial.println("Motor OFF: disconnected or muscle data timeout.");
  }
}


// ===== 测距并上传你的 Feed =====
void sendDistance() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  // 等待回波，最多30毫秒
  const unsigned long duration =
    pulseIn(ECHO_PIN, HIGH, 30000UL);

  if (duration == 0) {
    Serial.println("No echo; no distance sent.");
    return;
  }

  const float distanceCm =
    duration * 0.0343f / 2.0f;

  if (distanceCm < 2.0f || distanceCm > 400.0f) {
    Serial.println("Outside 2-400 cm; no distance sent.");
    return;
  }

  Serial.print("Distance (cm): ");
  Serial.println(distanceCm, 2);

  if (distanceFeed->save(distanceCm)) {
    Serial.println("Distance published to sensor-feed.");
  } else {
    Serial.println("Distance publish failed.");
  }
}


// ===== 初始化 =====
void setup() {
  Serial.begin(115200);

  digitalWrite(TRIG_PIN, LOW);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  if (MOTOR_ENABLED) {
    digitalWrite(MOTOR_PIN, LOW);
    pinMode(MOTOR_PIN, OUTPUT);
  }

  // 填好朋友的信息后，才订阅她的Feed
  if (FRIEND_USERNAME[0] != '\0' &&
      FRIEND_MUSCLE_FEED_KEY[0] != '\0') {

    muscleFeed = io.feed(
      FRIEND_MUSCLE_FEED_KEY,
      FRIEND_USERNAME
    );

    muscleFeed->onMessage(handleMuscle);

    Serial.println("Friend muscle feed configured.");
  } else {
    Serial.println("Friend feed empty; distance upload only.");
  }

  Serial.println("Connecting to Adafruit IO...");
  io.connect();

  // 不主动读取历史最后值，等待朋友的新数据
}


// ===== 主循环 =====
void loop() {
  updateMotor();

  // 持续处理网络连接和Feed消息
  io.run();

  updateMotor();

  const unsigned long now = millis();

  if (now - lastStatusTime >= STATUS_INTERVAL_MS) {
    lastStatusTime = now;

    Serial.print("Adafruit IO: ");
    Serial.println(io.statusText());
  }

  if (io.status() < AIO_CONNECTED) return;

  if (now - lastDistanceTime >= DISTANCE_INTERVAL_MS) {
    lastDistanceTime = now;
    sendDistance();
  }

  updateMotor();
}