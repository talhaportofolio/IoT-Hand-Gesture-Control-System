CODE ESP32

https://wokwi.com/projects/443753344972205057

PubSubClient@2.8

#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "Wokwi-GUEST";
const char* password = "";
const char* mqtt_server = "broker.hivemq.com";

WiFiClient espClient;
PubSubClient client(espClient);

int leds[] = {2, 4, 5, 18, 19};  // GPIO LED

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Menghubungkan ke ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi terhubung");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void callback(char* topic, byte* message, unsigned int length) {
  String msg;
  for (int i = 0; i < length; i++) {
    msg += (char)message[i];
  }

  int jumlah = msg.toInt();
  Serial.print("Pesan diterima: ");
  Serial.println(jumlah);

  // Matikan semua LED dulu
  for (int i = 0; i < 5; i++) {
    digitalWrite(leds[i], LOW);
  }

  // Nyalakan sesuai jumlah jari
  for (int i = 0; i < jumlah && i < 5; i++) {
    digitalWrite(leds[i], HIGH);
  }
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Menghubungkan ke MQTT...");
    // ✅ gunakan clientId unik biar tidak bentrok
    if (client.connect("ESP32Client-Wokwi")) {
      Serial.println("connected");
      client.subscribe("proyek/lampu");  // ✅ harus sama dengan di Python
    } else {
      Serial.print("gagal, rc=");
      Serial.print(client.state());
      Serial.println(" coba lagi dalam 5 detik");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  setup_wifi();

  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);

  for (int i = 0; i < 5; i++) {
    pinMode(leds[i], OUTPUT);
  }
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();   // ✅ penting supaya koneksi MQTT tetap hidup
}
