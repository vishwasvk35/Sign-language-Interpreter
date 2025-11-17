//paste the following code in arduino

#include <Wire.h>

// MPU6050 Registers
#define MPU_ADDR 0x68

// Hardcoded fifth flex sensor value
int flex5_value = 500;   // <-- adjust if needed

void setup() {
  Serial.begin(115200);
  Wire.begin();

  // Initialize MPU6050
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);  
  Wire.write(0);     
  Wire.endTransmission(true);

  Serial.println("System Ready...");
}

void loop() {

  // -------------------------------
  // FLEX SENSOR READINGS
  // -------------------------------
  int flex1 = analogRead(A0);
  int flex2 = analogRead(A1);
  int flex3 = analogRead(A2);
  int flex4 = analogRead(A3);

  int flex5 = flex5_value;   // <--- HARD CODED

  // -------------------------------
  // MPU6050 SENSOR READINGS
  // -------------------------------
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 14, true);

  int16_t accX = Wire.read() << 8 | Wire.read();
  int16_t accY = Wire.read() << 8 | Wire.read();
  int16_t accZ = Wire.read() << 8 | Wire.read();
  int16_t temp = Wire.read() << 8 | Wire.read();
  int16_t gyroX = Wire.read() << 8 | Wire.read();
  int16_t gyroY = Wire.read() << 8 | Wire.read();
  int16_t gyroZ = Wire.read() << 8 | Wire.read();

  // -------------------------------
  // FORMAT OUTPUT FOR PYTHON MODEL
  // -------------------------------
  Serial.print(flex1); Serial.print(",");
  Serial.print(flex2); Serial.print(",");
  Serial.print(flex3); Serial.print(",");
  Serial.print(flex4); Serial.print(",");
  Serial.print(flex5); Serial.print(",");     // Hardcoded 5th flex

  Serial.print(accX); Serial.print(",");
  Serial.print(accY); Serial.print(",");
  Serial.print(accZ); Serial.print(",");

  Serial.print(gyroX); Serial.print(",");
  Serial.print(gyroY); Serial.print(",");
  Serial.println(gyroZ);

  delay(1000); // ~50 Hz sampling rate
}