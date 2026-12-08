#include "Adafruit_VL53L1X.h"
#include "Wire.h"
#define MUX_Address 0x70

Adafruit_VL53L1X lox1 = Adafruit_VL53L1X();
Adafruit_VL53L1X lox2 = Adafruit_VL53L1X();

void tcaselect(uint8_t i2c_bus) {
  if (i2c_bus > 7) return;
  Wire.beginTransmission(MUX_Address);
  Wire.write(1 << i2c_bus);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  pinMode(10, OUTPUT);
  pinMode(11, OUTPUT);
  pinMode(12, OUTPUT);
  pinMode(13, OUTPUT);
  while (!Serial) {
    delay(1);
  }
  tcaselect(0);
  Serial.println("Adafruit VL53L1X test 1");
  if (!lox1.begin(0x29, &Wire)) {
    Serial.println(F("Failed to boot VL53L1X 1"));
    while(1){
      digitalWrite(13,1);
      delay(70);
      digitalWrite(13,0);
      delay(70);
    };
  }
  if (!lox1.startRanging()) {
    Serial.println(F("Failed to start VL53L1X 1"));
    while(1) {
      digitalWrite(13,1);
      delay(70);
      digitalWrite(13,0);
      delay(70);
    };
  }
  tcaselect(1);
  Serial.println("Adafruit VL53L1X test 2");
  if (!lox2.begin(0x29, &Wire)) {
    Serial.println(F("Failed to boot VL53L1X 2"));
    while(1){
      digitalWrite(13,1);
      delay(700);
      digitalWrite(13,0);
      delay(700);
    };
  }
  if (!lox2.startRanging()) {
    Serial.println(F("Failed to start VL53L1X 2"));
    while(1) {
      digitalWrite(13,1);
      delay(700);
      digitalWrite(13,0);
      delay(700);
    };
  }
  lox1.setTimingBudget(50);
  lox2.setTimingBudget(50);
}
int dist1, dist2 = 0;

void loop() {
  int16_t measure1;
  int16_t measure2;
  delay(10);
  tcaselect(0);
  delay(10);
  //ftof
  if (lox1.dataReady()) {
    measure1 = lox1.distance();
    lox1.clearInterrupt();
    if (measure1 >= 0) {
      dist1 = measure1;
      Serial.print("Distance TOF1 (mm): ");
      Serial.println(dist1);
      if (dist1 < 400) {
        digitalWrite(12, HIGH);
        digitalWrite(11,LOW);
      } else if (dist1 < 400){
        digitalWrite(12,LOW);
        digitalWrite(11,HIGH);
      }else {
        digitalWrite(12, LOW);
        digitalWrite(11,LOW);
      }
    } else {
      digitalWrite(12, LOW);
      digitalWrite(11,LOW);
    }
  }
  delay(10);
  tcaselect(1);
  //stof
  delay(10);
  if (lox2.dataReady()) {
    measure2 = lox2.distance();
    lox2.clearInterrupt();
    if (measure2 >= 0) {
      dist2 = measure2;
      Serial.print("Distance TOF2 (mm): ");
      Serial.println(dist2);
      if (dist2 < 40) {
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