# Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

**Tugas Individu (Proyek Mini) - Pertemuan 10, Pemrograman Internet of Things**

| | |
|---|---|
| Nama | Yulia Nada Zahrah |
| NIM | 2410020111 |

## Deskripsi

Proyek ini membangun sistem kontrol jarak jauh berbasis MQTT. Suhu dipantau secara real-time lewat dashboard Node-RED, sedangkan relay dan kecerahan LED (PWM) dikendalikan dari dashboard yang sama.

Perangkat ESP32 digantikan oleh skrip Python yang berjalan di komputer. Sensor DHT22 disimulasikan, dan GPIO 26 serta GPIO 2 disimulasikan lewat tampilan di terminal.

```
iot_device.py (Python)  <-->  Mosquitto (MQTT)  <-->  Node-RED Dashboard
```

## Fitur

- Mengirim data suhu (simulasi DHT22) setiap **3 detik**
- Kontrol relay **ON/OFF** pada GPIO 26 lewat `ui_switch`
- Kontrol kecerahan LED **PWM 0-255** pada GPIO 2 lewat `ui_slider`
- Feedback status relay dan nilai PWM dari perangkat kembali ke dashboard
- Validasi input: perintah relay selain `ON`/`OFF` dan nilai PWM di luar 0-255 ditolak

## Topik MQTT

| Fungsi | Topik | Arah |
|---|---|---|
| Suhu (DHT22 simulasi) | `iot/2410020111/sensor/suhu` | Python → Node-RED |
| Relay (`ON`/`OFF`, GPIO 26) | `iot/2410020111/aktuator/relay` | Node-RED → Python |
| PWM LED (`0`-`255`, GPIO 2) | `iot/2410020111/aktuator/pwm` | Node-RED → Python |
| Feedback relay | `iot/2410020111/status/relay` | Python → Node-RED |
| Feedback PWM | `iot/2410020111/status/pwm` | Python → Node-RED |

## Isi Repositori

| File / Folder | Keterangan |
|---|---|
| `flow-tugas-individu.json` | Hasil ekspor flow Node-RED (`mqtt in`, `ui_gauge`, `ui_switch`, `ui_slider`) |
| `iot_device.py` | Kode Python pengganti ESP32 |
| `screenshots/` | Screenshot dashboard dan hasil pengujian |
| `demo.mp4` | Video demo kontrol dari dashboard ke perangkat (maks. 60 detik) |

> Kalau video tidak diunggah ke repositori karena ukurannya besar, tulis link-nya di sini: (isi link Google Drive)

## Prasyarat

- [Mosquitto](https://mosquitto.org/download/) berjalan di `localhost:1883`
- Python 3 dengan library `paho-mqtt`
- Node-RED dengan palet `node-red-dashboard`

## Cara Menjalankan

1. Pastikan Mosquitto berjalan (Windows: `net start mosquitto`).
2. Pasang library Python:
   ```
   py -m pip install paho-mqtt
   ```
3. Pasang node dashboard di Node-RED lewat **Manage palette → Install**, cari `node-red-dashboard`.
4. Jalankan Node-RED:
   ```
   node-red
   ```
5. Di Node-RED, pilih **Menu → Import**, pilih file `flow-tugas-individu.json`, lalu klik **Deploy**.
6. Jalankan perangkat di terminal lain:
   ```
   py iot_device.py
   ```
7. Buka dashboard di browser: <http://localhost:1880/ui>

## Hasil Pengujian

### Dashboard yang berjalan

Gauge suhu, switch relay, slider PWM, serta status relay dan nilai PWM.

![Dashboard]("C:\tugas-individu-10\screenshots\1.png")

### Terminal Python saat dikontrol dari dashboard

Data suhu terkirim tiap 3 detik, perintah relay dan PWM dari dashboard diterima perangkat.

![Terminal Python]("C:\tugas-individu-10\screenshots\2.png")

### Pengujian tanpa dashboard

Perintah dikirim langsung dengan `mosquitto_pub`, dan data dipantau dengan `mosquitto_sub`.

![Pengujian Mosquitto](screenshots/3-pengujian-mosquitto.png)

Contoh perintah:

```
mosquitto_pub -h localhost -t "iot/2410020111/aktuator/relay" -m "ON"
mosquitto_pub -h localhost -t "iot/2410020111/aktuator/pwm" -m "128"
mosquitto_sub -h localhost -t "iot/2410020111/#" -v
```

### Kontrol relay (GPIO 26)

![Relay]("C:\tugas-individu-10\screenshots\4.png")

### Kontrol PWM (GPIO 2)

Nilai 128 menghasilkan 50%, 255 menghasilkan 100%, dan 0 menghasilkan 0%.

![PWM]("C:\tugas-individu-10\screenshots\5.png")

### Validasi input tidak valid

Perintah relay `BLAH` dan nilai PWM `300` ditolak oleh perangkat.

![Input tidak valid]("C:\tugas-individu-10\screenshots\6.png")

## Ringkasan Pengujian

| Pengujian | Hasil yang diharapkan | Status |
|---|---|---|
| Gauge suhu | Berubah setiap 3 detik | Berhasil |
| Switch relay ON | `GPIO 26 RELAY MENYALA`, status dashboard ON | Berhasil |
| Switch relay OFF | `GPIO 26 RELAY MATI`, status dashboard OFF | Berhasil |
| Slider PWM | Kecerahan LED mengikuti nilai slider | Berhasil |
| Relay `BLAH` | Ditolak, status tidak berubah | Berhasil |
| PWM `300` | Ditolak karena di luar rentang 0-255 | Berhasil |

## Catatan

GPIO 26 dan GPIO 2 disimulasikan lewat `print` di terminal. Pada ESP32 atau Raspberry Pi asli, fungsi `set_relay()` dan `set_pwm()` diganti dengan perintah GPIO sungguhan, dan fungsi baca suhu diganti dengan pembacaan DHT22 asli.
