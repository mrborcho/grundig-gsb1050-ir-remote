#include <IRremote.hpp>

const int IR_PIN = 11; // pin de señal del receptor IR

void setup() {
  Serial.begin(9600);
  IrReceiver.begin(IR_PIN, ENABLE_LED_FEEDBACK);
  Serial.println("Lector IR listo. Apunta el mando y pulsa un boton...");
}

void loop() {
  if (IrReceiver.decode()) {
    IrReceiver.printIRResultShort(&Serial); // muestra protocolo, direccion, comando
    Serial.print("Comando (hex): 0x");
    Serial.println(IrReceiver.decodedIRData.command, HEX);
    Serial.println("---");
    IrReceiver.resume(); // listo para recibir el siguiente
  }
}
