# Mando IR para Grundig GSB 1050

Proyecto para controlar una barra de sonido **Grundig GSB 1050** cuyo mando original dejó de funcionar. Los códigos IR se capturaron uno a uno con un Arduino y un receptor IR, y con ellos se montó una app Android que usa el emisor IR del móvil.

## Hardware usado
- Arduino Uno R3 (compatible Elegoo)
- Receptor IR (módulo de 3 pines G/R/Y)
- Barra de sonido Grundig GSB 1050
- Móvil Android con emisor IR (IR blaster) para usar la app

## Conexión del receptor IR al Arduino
| Receptor IR | Arduino Uno |
|---|---|
| G (GND) | GND |
| R (VCC) | 5V |
| Y (Signal) | D11 |

## Captura de códigos IR
Se usó el sketch [`ir_test/ir_test.ino`](ir_test/ir_test.ino) con la librería [IRremote](https://github.com/Arduino-IRremote/Arduino-IRremote) para leer las señales del mando original.

1. Cargar `ir_test/ir_test.ino` en el Arduino.
2. Abrir el monitor serie a 9600 baudios.
3. Apuntar el mando al receptor y pulsar cada botón para anotar el comando.

También se incluye un pequeño monitor web en Python ([`ir_web/ir_web.py`](ir_web/ir_web.py)) que lee el puerto serie y muestra los códigos recibidos en `http://127.0.0.1:8765`:

```bash
pip install pyserial
python ir_web/ir_web.py
```

## Códigos capturados (Grundig GSB 1050)

- **Protocolo:** NEC
- **Address:** `0xA6DF`
- **Formato:** 32 bits, LSB first

| Función | Comando (hex) |
|---|---:|
| Power (encendido/apagado) | 0x12 |
| AUX | 0x24 |
| Bluetooth | 0x26 |
| Óptico | 0x28 |
| USB | 0x2C |
| HDMI | 0x2D |
| Volumen - | 0x31 |
| Volumen + | 0x32 |
| Modo Sport | 0x36 |
| Modo Película | 0x39 |
| Modo Música | 0x3B |
| Treble + (agudos) | 0x41 |
| Treble - (agudos) | 0x43 |
| Bass - (graves) | 0x47 |
| Bass + (graves) | 0x48 |
| Surround On/Off | 0x4E |
| Modo Voz | 0x53 |
| Mute (silencio) | 0x6C |

## App Android
En la carpeta [`SoundbarRemote/`](SoundbarRemote/) está la app Android (**Mando GSB 1050**, `com.example.soundbarremote`) que envía estos códigos NEC por el emisor IR del teléfono.

- Requisito: móvil Android con IR blaster.
- Compilar/instalar con Android Studio, o generar el APK con Gradle.
- Los botones y códigos están definidos en `app/src/main/java/com/example/soundbarremote/MainActivity.kt`.

## Añadir un botón nuevo
1. Capturar el comando con `ir_test.ino`.
2. Añadir la entrada en `MainActivity.kt` y el botón en `activity_main.xml`.
3. Recompilar e instalar la app.
