
#include <WiFi.h>
#include <PubSubClient.h>
#include <DHTesp.h>
#include <math.h>

// WiFi settings
const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASSWORD = "";

// MQTT settings
const char* MQTT_SERVER = "broker.hivemq.com";
const int MQTT_PORT = 1883;
const char* MQTT_TOPIC = "forestguard/saif/device01/telemetry";

WiFiClient espClient;
PubSubClient mqttClient(espClient);

DHTesp dht;

// Sensor pins
#define DHT_PIN 15
#define SMOKE_PIN 34
#define FLAME_PIN 25

// Indicator pins
#define RED_LED 14
#define YELLOW_LED 27
#define GREEN_LED 26
#define BUZZER_PIN 13

unsigned long lastPublish = 0;
const unsigned long PUBLISH_INTERVAL = 5000;

// Connect to WiFi
void connectWiFi() {
  Serial.print("Connecting to WiFi...");

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD, 6);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi connected!");
  Serial.println(WiFi.localIP());
}

// Connect to MQTT
void connectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Connecting to MQTT...");

    String clientId = "ForestGuard-Saif-" +
                      String((uint32_t)ESP.getEfuseMac(), HEX);

    if (mqttClient.connect(clientId.c_str())) {
      Serial.println("MQTT connected!");

      digitalWrite(GREEN_LED, HIGH);
      digitalWrite(YELLOW_LED, LOW);
      digitalWrite(RED_LED, LOW);
    } else {
      Serial.print("MQTT failed. State: ");
      Serial.println(mqttClient.state());

      digitalWrite(YELLOW_LED, HIGH);
      digitalWrite(GREEN_LED, LOW);

      delay(3000);
    }
  }
}

void setup() {
  Serial.begin(115200);

  dht.setup(DHT_PIN, DHTesp::DHT22);

  pinMode(SMOKE_PIN, INPUT);
  pinMode(FLAME_PIN, INPUT_PULLUP);

  pinMode(RED_LED, OUTPUT);
  pinMode(YELLOW_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  digitalWrite(RED_LED, LOW);
  digitalWrite(YELLOW_LED, HIGH);
  digitalWrite(GREEN_LED, LOW);
  noTone(BUZZER_PIN);

  connectWiFi();

  mqttClient.setServer(MQTT_SERVER, MQTT_PORT);

  connectMQTT();

  Serial.println("FOREST GUARD started!");
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    digitalWrite(RED_LED, HIGH);
    digitalWrite(GREEN_LED, LOW);
    connectWiFi();
  }

  if (!mqttClient.connected()) {
    digitalWrite(YELLOW_LED, HIGH);
    digitalWrite(GREEN_LED, LOW);
    connectMQTT();
  }

  mqttClient.loop();

  // Read sensors
  TempAndHumidity data = dht.getTempAndHumidity();

  int smokeValue = analogRead(SMOKE_PIN);
  bool flameDetected = digitalRead(FLAME_PIN) == LOW;

  // Check DHT22 readings
  if (isnan(data.temperature) || isnan(data.humidity)) {
    Serial.println("DHT22 reading failed!");
    delay(200);
    return;
  }

  // Publish every 5 seconds
  if (millis() - lastPublish >= PUBLISH_INTERVAL) {
    lastPublish = millis();

    char payload[256];

    snprintf(payload, sizeof(payload),
      "{\"device_id\":\"forest_guard_01\","
      "\"temperature\":%.2f,"
      "\"humidity\":%.2f,"
      "\"smoke\":%d,"
      "\"flame\":%s}",
      data.temperature,
      data.humidity,
      smokeValue,
      flameDetected ? "true" : "false"
    );

    if (mqttClient.publish(MQTT_TOPIC, payload)) {
      Serial.println("MQTT message published:");
      Serial.println(payload);
    } else {
      Serial.println("MQTT publish failed!");
    }
  }

  delay(200);
}
