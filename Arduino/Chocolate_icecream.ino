
#include <Wire.h>
#include <SoftwareSerial.h> 
#ifdef __AVR__
 #include <avr/power.h>
#endif
#define AIR 7

long duration; // Time for sound to travel
int distance; 
const int dus_trig = 6;
const int dus_echo = 5;

const int aus_trig = 4;
const int aus_echo = 3;

const int dir = 9;

const int relay = 2;

// uart rx, tx
SoftwareSerial uart(7, 8);

#define SLAVE 0x04

int delayval = 10; 
int flag = 0, out = 0, intr = 0;

int val = 0;

void setup() {
  Serial.begin(9600);
  uart.begin(115200);
  uart.write("a");

  Wire.begin(SLAVE);
  Wire.onReceive(receiveData);
  Wire.onRequest(sendData);

 // pinMode(air, INPUT);

  pinMode(relay,OUTPUT);

  digitalWrite(relay,HIGH);

  pinMode(dus_trig, OUTPUT);
  pinMode(dus_echo, INPUT);

  pinMode(aus_trig,OUTPUT);
  pinMode(aus_echo,INPUT);
 //digital communication
  pinMode(10, INPUT);
  pinMode(11, INPUT);
  pinMode(12, INPUT);
  pinMode(13, INPUT);
  
}

void loop() {

  if (intr != 0) {
    if (intr == 1) {
      out = 0;

      if (uart.available() > 0 && uart.read() == 's') {
        out = 1;
        digitalWrite(relay, LOW);
        intr = 0;
      } else if (digitalRead(13)) {
        out = 2;
        digitalWrite(relay, LOW);
        intr = 0;
      }
    }

    if (intr == 2) {
      if (uart.available() > 0 && uart.read() == 's') {
        digitalWrite(relay, LOW);
        intr = 0;
      }
    }
  }

  if (flag == 1){
    Serial.println(val);
    if (val == 0){
      //Serial.println("test");
      delay(1);
      out = 24;
    }
    if (val == 1){
      //AIR
      delay(1);
      out = analogRead(AIR)/8;
    }
    if (val == 2){
      delay(1);
      uart.print("x");
      intr = 1;
     
      
    }
    if(val==3){
      delay(1);//reset
      intr=0;
      out=0;
      digitalWrite(relay,HIGH);
    }
    if(val==4){
      //AUS
      digitalWrite(aus_trig, LOW);
      delayMicroseconds(2);
      digitalWrite(aus_trig, HIGH);
      delayMicroseconds(10);
      digitalWrite(aus_trig, LOW);
      duration = pulseIn(aus_echo, HIGH);
      distance = duration * 0.034/2;
      out = max(0, min(distance, 127));
      //out = min(duration/20, 127);  
      delay(10);
      //Serial.println(out);   
    }
    if(val==5){
     digitalWrite(dus_trig, LOW); // Ensure pin is low
     delayMicroseconds(2);       // Wait 2 microseconds
     digitalWrite(dus_trig, HIGH); // Send a 10us pulse
     delayMicroseconds(10);
     digitalWrite(dus_trig, LOW);  // End pulse
     delayMicroseconds(10);
     duration = pulseIn(dus_echo, HIGH);
     distance = duration * 0.34 / 2;
     out = max(0, min(distance, 120));
     delay(10);  
    }
    if(val == 6){
      delay(1);
      if (digitalRead(10) && digitalRead(11) && digitalRead(12) && digitalRead(13))  {
        out = 1;
      }else if (digitalRead(10) && digitalRead(11) && digitalRead(12) && !digitalRead(13))  {
        out = 2;
      }else if (digitalRead(10) && digitalRead(11) && !digitalRead(12) && digitalRead(13))  {
        out = 3;
      }else if (digitalRead(10) && digitalRead(11) && !digitalRead(12) && !digitalRead(13))  {
        out = 4;
      }else if (digitalRead(10) && !digitalRead(11) && digitalRead(12) && digitalRead(13))  {
        out = 5;
      }else if (digitalRead(10) && !digitalRead(11) && digitalRead(12) && !digitalRead(13))  {
        out = 6;
      }else if (digitalRead(10) && !digitalRead(11) && !digitalRead(12) && digitalRead(13))  {
        out = 7;
      }else if (digitalRead(10) && !digitalRead(11) && !digitalRead(12) && !digitalRead(13))  {
        out = 8;
      }else if (!digitalRead(10) && digitalRead(11) && digitalRead(12) && digitalRead(13))  {
        out = 9;
      }else if (!digitalRead(10) && digitalRead(11) && digitalRead(12) && !digitalRead(13))  {
        out = 10;
      }else if (!digitalRead(10) && digitalRead(11) && !digitalRead(12) && digitalRead(13))  {
        out = 11;
      }else if (!digitalRead(10) && digitalRead(11) && !digitalRead(12) && !digitalRead(13))  {
        out = 12;
      }else if (!digitalRead(10) && !digitalRead(11) && digitalRead(12) && digitalRead(13))  {
        out = 13;
      }else if (!digitalRead(10) && !digitalRead(11) && digitalRead(12) && !digitalRead(13))  {
        out = 14;
      }else if (!digitalRead(10) && !digitalRead(11) && !digitalRead(12) && digitalRead(13))  {
        out = 15;
      }else if (!digitalRead(10) && !digitalRead(11) && !digitalRead(12) && !digitalRead(13))  {
        out = 0;
      } else {
        out = 0;
      }
    }
    if(val==7){
      uart.print('b');
      intr=2;
    }
    if(val==9){
      uart.print('w');
      intr=2;
    }
    /*
    if(val==10){
      uart.write('f');
      intr=2;
    }*/
    if (val == 10) {
      //Serial.println("VAL 10 TRIGGERED!");
      uart.write('f');
      //Serial.println("Sent 'f' to OpenMV");
      intr = 2;
    
    }
    if(val==11){
      uart.print('c');
      intr=2;
    }
    if(val==12){
      uart.print('e');
      intr=2;
    }
    if(val==13){
      uart.print('d');
      intr=2;
    }
    if(val==14){
      uart.print('g');
      intr=2;
    }
    if(val==15){
      uart.print('r');
      intr=2;
    }
    if(val == 21){
      delay(1);
      out = digitalRead(9);
    }
    if(val == 22){
      if(digitalRead(13)&&!digitalRead(10)){
        out=2;
      }else if(digitalRead(13)&&digitalRead(10)){
        out=1;
      }else{
        out=0;
      }
    }
    if(val == 23){
      //Serial.print(digitalRead(12));
      //Serial.println(digitalRead(11));
      if(digitalRead(12)&&!digitalRead(11)){
        out=2;
      }else if(digitalRead(12)&&digitalRead(11)){
        out=1;
      }else{
        out=0;
      }
    }
     if(val==24){//relay trigger
      digitalWrite(2,LOW);
    }
    flag = 0;
  }

}

void receiveData(int byteCount) {
  while (Wire.available() > 0) {
    val = Wire.read();
    flag = 1;
  }
}

void sendData() {
  Serial.println("output" + String(out));
  Wire.write(out);

  

}