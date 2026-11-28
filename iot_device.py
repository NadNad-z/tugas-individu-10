"""
Tugas Individu Pertemuan 10 - Perangkat IoT (pengganti ESP32)
Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

Fungsi:
1. Mengirim data suhu (simulasi DHT22) setiap 3 detik
2. Menerima perintah relay "ON"/"OFF"  -> mengendalikan GPIO 26 (simulasi)
3. Menerima nilai PWM 0-255            -> mengatur kecerahan LED di GPIO 2 (simulasi)
4. Mengirim feedback status relay dan PWM ke broker
"""
import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
NIM = "2410020111"               # <-- ganti kalau NIM kamu berbeda

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_CLIENT_ID = f"PythonDevice-{NIM}"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"
TOPIC_STATUS_RELAY = f"iot/{NIM}/status/relay"   # feedback
TOPIC_STATUS_PWM = f"iot/{NIM}/status/pwm"       # feedback

PIN_RELAY = 26                   # GPIO relay
PIN_LED = 2                      # GPIO LED (PWM)
INTERVAL_PUBLISH = 3             # detik

# ================= STATE =================
relay_state = "OFF"
pwm_value = 0


# ================= AKTUATOR (SIMULASI GPIO) =================
def set_relay(state):
    """Kendalikan relay di GPIO 26. Di ESP32/Raspberry Pi asli: digitalWrite / GPIO.output."""
    global relay_state
    relay_state = state
    print(f"[GPIO {PIN_RELAY}] RELAY {'MENYALA' if state == 'ON' else 'MATI'}")


def set_pwm(nilai):
    """Atur kecerahan LED di GPIO 2 (0-255). Di ESP32 asli: ledcWrite / analogWrite."""
    global pwm_value
    pwm_value = nilai
    persen = round(nilai / 255 * 100)
    bar = "#" * (persen // 5) + "-" * (20 - persen // 5)
    print(f"[GPIO {PIN_LED}] PWM = {nilai}/255  [{bar}] {persen}%")


# ================= CALLBACK MQTT (paho-mqtt v2) =================
def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        print("[MQTT] Terhubung ke broker")
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe: {TOPIC_PWM}")
        # Kirim status awal supaya dashboard langsung sinkron
        client.publish(TOPIC_STATUS_RELAY, relay_state, qos=0)
        client.publish(TOPIC_STATUS_PWM, str(pwm_value), qos=0)
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload.upper() in ("ON", "1"):
            set_relay("ON")
        elif payload.upper() in ("OFF", "0"):
            set_relay("OFF")
        else:
            print(f"[RELAY] Perintah tidak dikenal: {payload}")
            return
        client.publish(TOPIC_STATUS_RELAY, relay_state, qos=0)

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
        except ValueError:
            print(f"[PWM] Nilai bukan angka: {payload}")
            return
        if not 0 <= nilai <= 255:
            print(f"[PWM] Di luar rentang 0-255: {nilai}")
            return
        set_pwm(nilai)
        client.publish(TOPIC_STATUS_PWM, str(pwm_value), qos=0)


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


# ================= SENSOR =================
_suhu = 28.0

def baca_dht22():
    """
    Simulasi DHT22 (suhu berubah halus, bukan loncat acak).
    Untuk DHT22 asli di Raspberry Pi, ganti dengan:
        import Adafruit_DHT
        hum, temp = Adafruit_DHT.read_retry(Adafruit_DHT.DHT22, 4)
        return round(temp, 1) if temp is not None else None
    """
    global _suhu
    _suhu += random.uniform(-0.6, 0.6)
    _suhu = max(24.0, min(33.0, _suhu))
    return round(_suhu, 1)


def publish_loop(client):
    """Thread terpisah: kirim suhu tiap INTERVAL_PUBLISH detik."""
    while True:
        try:
            suhu = baca_dht22()
            if suhu is not None:
                client.publish(TOPIC_SUHU, str(suhu), qos=0)
                print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        except Exception as err:
            print(f"[SENSOR] Error: {err}")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()
    time.sleep(1)

    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
