#include "Adafruit_VL53L1X.h"
#include "Wire.h"

Adafruit_VL53L1X lox2 = Adafruit_VL53L1X();

void setup() {
  Serial.begin(19200);
  Wire.begin();
  pinMode(10, OUTPUT);
  pinMode(11, OUTPUT);
  pinMode(12, OUTPUT);
  pinMode(13, OUTPUT);
  while (!Serial) {
    delay(1);
  }
  Serial.println("Adafruit VL53L1X test 2");
  if (!lox2.begin(0x29, &Wire)) {
    Serial.println(F("Failed to boot VL53L1X 2"));
    while(1){
      digitalWrite(13,1);
      delay(700);
      digitalWrite(13,0);
      delay(700);
    }
  }
  if (!lox2.startRanging()) {
    Serial.println(F("Failed to start VL53L1X 2"));
    while(1) {
      digitalWrite(13,1);
      delay(700);
      digitalWrite(13,0);
      delay(700);
    }
  }
  lox2.setTimingBudget(50);
}
int dist2 = 0;

void loop() {
  int16_t measure2;
  delay(10);
  //stof
  delay(10);

  if (lox2.dataReady()) {
    measure2 = lox2.distance();
    lox2.clearInterrupt();
    if (measure2 >= 0) {
      dist2 = measure2;
      Serial.print("Distance TOF2 (mm): ");
      Serial.println(dist2);
      if (dist2 <40) {
        digitalWrite(10,LOW);
        digitalWrite(13, HIGH);
      }else if (dist2 < 40){
        digitalWrite(10,HIGH);
        digitalWrite(13, HIGH);
      } else {
        digitalWrite(10,LOW);
        digitalWrite(13, LOW);
      }
    } else {
      digitalWrite(10,LOW);
      digitalWrite(13, LOW);
    }
  }
  delay(10);
}