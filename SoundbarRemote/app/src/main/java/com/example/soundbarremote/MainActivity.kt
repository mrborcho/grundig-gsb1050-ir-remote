package com.example.soundbarremote

import android.content.Context
import android.hardware.ConsumerIrManager
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    // Grundig GSB 1050
    // Protocolo NEC, Address = 0xA6DF
    private val address = 0xA6DF

    // Comandos capturados (confirmados)
    private val CMD_POWER: Int = 0x12       // Encendido / apagado
    private val CMD_AUX: Int = 0x24         // AUX
    private val CMD_BLUETOOTH: Int = 0x26   // Bluetooth
    private val CMD_OPTICAL: Int = 0x28     // Óptico
    private val CMD_USB: Int = 0x2C         // USB
    private val CMD_HDMI: Int = 0x2D        // HDMI
    private val CMD_VOL_DOWN: Int = 0x31    // Bajar volumen
    private val CMD_VOL_UP: Int = 0x32      // Subir volumen
    private val CMD_SPORT: Int = 0x36       // Modo Sport
    private val CMD_MOVIE: Int = 0x39       // Modo Película
    private val CMD_MUSIC: Int = 0x3B       // Modo Música
    private val CMD_TREBLE_UP: Int = 0x41   // Subir agudos (treble)
    private val CMD_TREBLE_DOWN: Int = 0x43 // Bajar agudos (treble)
    private val CMD_BASS_DOWN: Int = 0x47   // Bajar graves (bass)
    private val CMD_BASS_UP: Int = 0x48     // Subir graves (bass)
    private val CMD_SURROUND: Int = 0x4E    // Surround on/off (toggle)
    private val CMD_VOICE: Int = 0x53       // Modo Voz
    private val CMD_MUTE: Int = 0x6C        // Silencio (mute)

    private var irManager: ConsumerIrManager? = null
    private lateinit var status: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        status = findViewById(R.id.status)
        irManager = getSystemService(Context.CONSUMER_IR_SERVICE) as? ConsumerIrManager

        val hasIr = irManager?.hasIrEmitter() == true
        status.text = if (hasIr) {
            "Listo · emisor IR detectado"
        } else {
            "Este móvil no tiene emisor IR"
        }

        bind(R.id.btnPower, "Power", CMD_POWER)
        bind(R.id.btnMute, "Mute", CMD_MUTE)
        bind(R.id.btnVolUp, "Vol +", CMD_VOL_UP)
        bind(R.id.btnVolDown, "Vol -", CMD_VOL_DOWN)

        bind(R.id.btnAux, "AUX", CMD_AUX)
        bind(R.id.btnBluetooth, "Bluetooth", CMD_BLUETOOTH)
        bind(R.id.btnOptical, "Óptico", CMD_OPTICAL)
        bind(R.id.btnUsb, "USB", CMD_USB)
        bind(R.id.btnHdmi, "HDMI", CMD_HDMI)

        bind(R.id.btnMovie, "Película", CMD_MOVIE)
        bind(R.id.btnMusic, "Música", CMD_MUSIC)
        bind(R.id.btnVoice, "Voz", CMD_VOICE)
        bind(R.id.btnSport, "Sport", CMD_SPORT)

        bind(R.id.btnTrebleUp, "Treble +", CMD_TREBLE_UP)
        bind(R.id.btnTrebleDown, "Treble -", CMD_TREBLE_DOWN)
        bind(R.id.btnBassUp, "Bass +", CMD_BASS_UP)
        bind(R.id.btnBassDown, "Bass -", CMD_BASS_DOWN)

        bind(R.id.btnSurround, "Surround", CMD_SURROUND)
    }

    private fun bind(id: Int, label: String, command: Int) {
        val btn = findViewById<Button>(id)
        btn.setOnClickListener {
            sendNec(address, command, label)
        }
    }

    private fun sendNec(address: Int, command: Int, label: String) {
        val mgr = irManager
        if (mgr == null || !mgr.hasIrEmitter()) {
            Toast.makeText(this, "Sin emisor IR en este móvil", Toast.LENGTH_SHORT).show()
            return
        }

        val pattern = buildNecPattern(address, command)
        // NEC usa portadora de 38kHz
        mgr.transmit(38000, pattern)
        status.text = "Enviado: $label"
    }

    /**
     * Construye el patrón NEC (en microsegundos) para ConsumerIrManager.
     * Formato: address(16) + command(8) + ~command(8), LSB first.
     */
    private fun buildNecPattern(address: Int, command: Int): IntArray {
        val addrLo = address and 0xFF
        val addrHi = (address shr 8) and 0xFF
        val cmd = command and 0xFF
        val ncmd = cmd.inv() and 0xFF

        val pulses = ArrayList<Int>()
        // Leader
        pulses.add(9000) // on
        pulses.add(4500) // off

        fun addByte(value: Int) {
            for (i in 0 until 8) {
                val bit = (value shr i) and 1
                pulses.add(560) // burst on
                pulses.add(if (bit == 1) 1690 else 560) // space off
            }
        }

        addByte(addrLo)
        addByte(addrHi)
        addByte(cmd)
        addByte(ncmd)

        // End burst
        pulses.add(560)

        return pulses.toIntArray()
    }
}
