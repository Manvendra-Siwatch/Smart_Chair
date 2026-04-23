const int trigPin1 = 7;
const int echoPin1 = 6;

const int trigPin2 = 5;
const int echoPin2 = 4;

long duration1, duration2;
float distance1, distance2;

void setup() {
  Serial.begin(9600);

  pinMode(trigPin1, OUTPUT);
  pinMode(echoPin1, INPUT);

  pinMode(trigPin2, OUTPUT);
  pinMode(echoPin2, INPUT);

  digitalWrite(trigPin1, LOW);
  digitalWrite(trigPin2, LOW);
  delay(1000);  // Let sensors stabilize
}

void loop() {
  // Sensor 1
  digitalWrite(trigPin1, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin1, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin1, LOW);

  duration1 = pulseIn(echoPin1, HIGH, 30000);  // timeout 30ms
  if (duration1 == 0) {
    Serial.print("Sensor 1: No Echo\t");
    distance1 = -1;
  } else {
    distance1 = duration1 * 0.034 / 2;
    Serial.print("Sensor 1: ");
    Serial.print(distance1);
    Serial.print(" cm\t");
  }

  // Sensor 2
  digitalWrite(trigPin2, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin2, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin2, LOW);

  duration2 = pulseIn(echoPin2, HIGH, 30000);  // timeout 30ms
  if (duration2 == 0) {
    Serial.println("Sensor 2: No Echo");
    distance2 = -1;
  } else {
    distance2 = duration2 * 0.034 / 2;
    Serial.print("Sensor 2: ");
    Serial.print(distance2);
    Serial.println(" cm");
  }

  delay(500);
}
