#include <Arduino.h>

const int echoPin = 20;
const int trigPin = 21;
long duracion;
int distancia;

// Motor A (Derecha)
const int enA = 5;  // GPIO5 para la velocidad (PWM)
const int in1 = 6;  // GPIO6 para la dirección
const int in2 = 7;  // GPIO7 para la dirección
// Motor B (Izquierda)
const int enB = 8;  // GPIO8 para la velocidad (PWM)
const int in3 = 10; // GPIO10 para la dirección
const int in4 = 4;  // GPIO4 para la dirección

const int freq = 5000;
const int canalPwmA = 0;
const int canalPwmB = 1;
const int resolucion = 8;

const int DISTANCIA_OBSTACULO = 15; // Si un objeto está a menos de 15 cm, nos detenemos.
const int VELOCIDAD_AVANCE = 200;   // Velocidad de 0 a 255

void moverAdelante(int velocidad) {
  digitalWrite(in1, HIGH);
  digitalWrite(in2, LOW);
  ledcWrite(canalPwmA, velocidad);
  
  digitalWrite(in3, HIGH);
  digitalWrite(in4, LOW);
  ledcWrite(canalPwmB, velocidad);
}

void detener() {
  digitalWrite(in1, LOW);
  digitalWrite(in2, LOW);
  ledcWrite(canalPwmA, 0);
  
  digitalWrite(in3, LOW);
  digitalWrite(in4, LOW);
  ledcWrite(canalPwmB, 0);
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("Iniciando Robot Evasor de Obstáculos...");

  // Configurar pines del sensor
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  Serial.println("Sensor Ultrasónico configurado.");

  // Configurar pines del puente H
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);
  pinMode(in3, OUTPUT);
  pinMode(in4, OUTPUT);

  // Configurar canales PWM para los motores
  ledcSetup(canalPwmA, freq, resolucion);
  ledcAttachPin(enA, canalPwmA);
  ledcSetup(canalPwmB, freq, resolucion);
  ledcAttachPin(enB, canalPwmB);
  Serial.println("Controlador de motores configurado.");

  // Detener los motores al inicio por seguridad
  detener();
}

void loop() {
  // 1. MEDIR DISTANCIA
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  duracion = pulseIn(echoPin, HIGH);
  distancia = duracion * 0.034 / 2;

  Serial.print("Distancia: ");
  Serial.print(distancia);
  Serial.print(" cm. ");

  // 2. TOMAR UNA DECISIÓN
  if (distancia < DISTANCIA_OBSTACULO && distancia > 0) {
    Serial.println("¡Obstáculo detectado! DETENIENDO.");
    detener();
  } else {
    Serial.println("Camino libre. AVANZANDO.");
    moverAdelante(VELOCIDAD_AVANCE);
  }

  delay(100);
}
