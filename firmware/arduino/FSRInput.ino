// === FSR Sensor Configuration ===
const int NUM_FSR = 8;
const int FSR_PINS[NUM_FSR] = {A0, A1, A2, A3, A4, A5, A6, A7};
const int BAUD_RATE = 9600;
const int DELAY_MS = 100;

void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);        // USB communication with laptop


  // Initialize FSR pins as inputs
  for (int i = 0; i < NUM_FSR; i++) {
    pinMode(FSR_PINS[i], INPUT);
  }
  
  delay(1000);
  Serial.println("FSR Data Logger Started - 8 Sensors");
}

void loop() {
  // Read all FSR sensors
  int fsrValues[NUM_FSR];
  
  for (int i = 0; i < NUM_FSR; i++) {
    fsrValues[i] = analogRead(FSR_PINS[i]);
  }
  
  // Send data to laptop via USB (your existing functionality)
  for (int i = 0; i < NUM_FSR; i++) {
    Serial.print(fsrValues[i]);
    if (i < NUM_FSR - 1) {
      Serial.print(",");
    }
  }
  Serial.println();
  
  
  delay(DELAY_MS);
}
