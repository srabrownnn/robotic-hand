
#include <Servo.h>
#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>

const char* ssid = "Redmi 12C";
const char* password = "12345678";

ESP8266WebServer server(80);

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

void handleMove() {
  String dir = server.arg("dir");

  if (dir == "left")        servo1.write(0);
  else if (dir == "right")  servo1.write(180);
  else if (dir == "forward")servo2.write(0);
  else if (dir == "back")   servo2.write(180);
  else if (dir == "up")     servo3.write(0);
  else if (dir == "down")   servo3.write(180);
  else if (dir == "open")   servo4.write(0);
  else if (dir == "close")  servo4.write(180);
  else if (dir == "center") {
    servo1.write(90);
    servo2.write(90);
    servo3.write(90);
    servo4.write(90);
  }

  Serial.println("Received command: " + dir);
  server.send(200, "text/plain", "Moved to: " + dir);
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n✅ Wi-Fi connected!");
  Serial.print("📡 IP Address: ");
  Serial.println(WiFi.localIP());

  servo1.attach(D1);
  servo2.attach(D2);
  servo3.attach(D5);
  servo4.attach(D6);

  servo1.write(360);
  servo2.write(90);
  servo3.write(90);
  servo4.write(90);

  server.on("/move", handleMove);
  server.begin();
  Serial.println("🌐 Server ready.");
}

void loop() {
  server.handleClient();
}
