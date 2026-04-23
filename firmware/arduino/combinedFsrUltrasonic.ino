/************************************************************
 * 8-FSR  + 2-Ultrasonic  COMBINED LOGGER ‑ MEGA 2560
 ************************************************************/

// ----------- FSR section ---------------------------------
const uint8_t NUM_FSR = 8;
const uint8_t FSR_PINS[NUM_FSR] = {A0, A1, A2, A3, A4, A5, A6, A7};

// ----------- Ultrasonic section --------------------------
const uint8_t trigPin1 = 7;
const uint8_t echoPin1 = 6;
const uint8_t trigPin2 = 5;
const uint8_t echoPin2 = 4;

// ----------- Serial speeds -------------------------------
const unsigned long USB_BAUD =  9600;   // Serial (USB)
const unsigned long ESP_BAUD = 115200;  // Serial1  -> ESP32

// ----------- Loop timing ---------------------------------
const unsigned long FSR_INTERVAL_MS = 100;   // update every 100 ms
const unsigned long US_INTERVAL_MS  = 100;   // update every 100 ms

// ---------------------------------------------------------
unsigned long lastFSRTime = 0;
unsigned long lastUSTime  = 0;

// Forward declaration
float getDistanceCM(uint8_t trig, uint8_t echo);

void setup()
{
  // Serial ports
  Serial.begin(USB_BAUD);     // USB to laptop
  //Serial1.begin(ESP_BAUD);    // Hardware-Serial-1 to ESP32

  // FSR pins
  for (uint8_t i = 0; i < NUM_FSR; i++)
    pinMode(FSR_PINS[i], INPUT);

  // Ultrasonic pins
  pinMode(trigPin1, OUTPUT);  pinMode(echoPin1, INPUT);
  pinMode(trigPin2, OUTPUT);  pinMode(echoPin2, INPUT);
  digitalWrite(trigPin1, LOW);
  digitalWrite(trigPin2, LOW);

  delay(1000);   // allow sensors to stabilise

  Serial.println(F("FSR + Ultrasonic Logger started"));
}

void loop()
{
  unsigned long now = millis();

  /* ---------- FSR handling ---------- */
  if (now - lastFSRTime >= FSR_INTERVAL_MS)
  {
    lastFSRTime = now;

    int fsrValues[NUM_FSR];
    for (uint8_t i = 0; i < NUM_FSR; i++)
      fsrValues[i] = analogRead(FSR_PINS[i]);

    // USB Serial output
    //Serial.print(F("FSR:"));
    for (uint8_t i = 0; i < NUM_FSR; i++) {
      Serial.print(fsrValues[i]);
      if (i < NUM_FSR - 1) Serial.print(',');
    }
    Serial.print(',');   // keep the line open – ultrasound data will follow

    // ESP32 output (comma separated, no labels)
    // for (uint8_t i = 0; i < NUM_FSR; i++) {
    //   Serial1.print(fsrValues[i]);
    //   Serial1.print(',');                 // always leave a comma – US data added later
    // }
  }

  /* ---------- Ultrasonic handling ---- */
  if (now - lastUSTime >= US_INTERVAL_MS)
  {
    lastUSTime = now;

    float dist1 = getDistanceCM(trigPin1, echoPin1);
    float dist2 = getDistanceCM(trigPin2, echoPin2);

    // Finish the USB line that already has the FSR part
    //Serial.print(F("US1:"));
    if (dist1 < 0) Serial.print(F("NA"));
    else           Serial.print(dist1, 1);
    //Serial.print("cm\tUS2:");

    Serial.print(',');
    
    if (dist2 < 0) Serial.print(F("NA"));
    else           Serial.print(dist2, 1);
    Serial.println();                 // <- finally end the line

    // Finish the ESP32 line
    if (dist1 < 0) Serial1.print("-1,");
    else           Serial1.print(dist1, 1), Serial1.print(',');
    if (dist2 < 0) Serial1.print("-1");
    else           Serial1.print(dist2, 1);
    Serial1.println();                    // end of line to ESP32
  }
}

/*****************************************************************
 * Helper: measure one HC-SR04 (returns distance in cm, ‑1 = no echo)
 *****************************************************************/
float getDistanceCM(uint8_t trig, uint8_t echo)
{
  digitalWrite(trig, LOW);  delayMicroseconds(2);
  digitalWrite(trig, HIGH); delayMicroseconds(10);
  digitalWrite(trig, LOW);

  unsigned long us = pulseIn(echo, HIGH, 30000);   // 30 ms timeout ≈ 5 m
  if (us == 0) return -1.0;                        // no echo
  return (us * 0.0343f) / 2.0f;                    // sound speed 343 m/s
}
