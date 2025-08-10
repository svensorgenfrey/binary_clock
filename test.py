import machine
import network
import time
import utime

all_leds = [6, 7, 8, 9, 10, 11, 18, 19, 20, 21, 22]


# alle LEDs aus
def all_leds_off():
    for i in all_leds:
        machine.Pin(i, machine.Pin.OUT).value(0)


# alle LEDs an
def all_leds_on():
    for i in all_leds:
        machine.Pin(i, machine.Pin.OUT).value(1)


# WLAN-Verbindung
def connect_wifi():
    # WLAN-Zugangsdaten
    SSID = 'XDataHub'
    PASSWORD = 'Vd5zeX4vmByLu6ybUFnQDS&sgsqecK'

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)

    # Warten, bis die Verbindung hergestellt ist
    max_wait = 10
    while max_wait > 0:
        if wlan.isconnected():
            break
        max_wait -= 1
        print('Warten auf WLAN-Verbindung...')
        time.sleep(1)

    if wlan.isconnected():
        print('WLAN verbunden, IP-Adresse:', wlan.ifconfig()[0])
    else:
        print('WLAN-Verbindung fehlgeschlagen.')
        # Optional: Reset oder Fehlerbehandlung


# In main.py, nachdem WLAN verbunden ist
def ntp_sync():
    # Dummy-Zeit setzen, um die RTC in einen gültigen Zustand zu bringen
    rtc = machine.RTC()
    rtc.datetime((2025, 1, 1, 0, 0, 0, 0, 0))
    
    ntptime.host = 'de.pool.ntp.org' # Du kannst auch einen anderen Server wählen
        
    max_retries = 5
    for i in range(max_retries):
        try:
            print(f"Versuche NTP-Sync (Versuch {i+1}/{max_retries})...")
            ntptime.settime()
            print("Uhrzeit erfolgreich synchronisiert.")
            return True
        except Exception as e:
            print(f"Fehler bei NTP-Sync: {e}. Versuche es erneut...")
            utime.sleep(2) # Kurze Pause vor dem nächsten Versuch
    print(f"NTP-Sync nach {max_retries} Versuchen fehlgeschlagen.")
    return False

    # Um die aktuelle Uhrzeit auszulesen:
    # machine.RTC().datetime() gibt ein Tupel zurück:
    # (Jahr, Monat, Tag, Wochentag, Stunde, Minute, Sekunde, Millisekunde)
    # Wochentag: Montag=0, Sonntag=6

    # Die RTC des Pico speichert die UTC-Zeit. Für die lokale Zeit (CEST) musst du die Zeitzone berücksichtigen.
    # Deutschland (CEST) ist UTC+2 im Sommer, UTC+1 im Winter.
    # Du musst diese Offset manuell hinzufügen.


def get_utc_time():
    # aktuelle UTC-Zeit von der RTC zu erhalten
    rtc = machine.RTC()
    current_datetime_utc = rtc.datetime()
    print("Aktuelle UTC-Uhrzeit:", current_datetime_utc)

    # Um eine lesbare Zeit in CE(S)T zu erhalten, fügen wir den Offset hinzu.
    # Für CE(S)T ist der Offset +2 Stunden (im Sommer) bzw. +1 Stunde (im Winter).
    # Da ich (Sven) in Deutschland bin, ist dies relevant.
    # Eine einfache Methode ist, die Sekunden seit dem Epoch zu bekommen und dann den Offset hinzuzufügen.

    # Hole die Sekunden seit dem 1.1.2000 (MicroPython's Epoch)
    seconds_since_2000 = utime.time()

    # Füge den Zeitzonen-Offset hinzu (z.B. 2 Stunden * 3600 Sekunden für CEST)
    # Beachte, dass dies keine automatische Sommer-/Winterzeitumstellung berücksichtigt.
    # Dafür bräuchtest du eine komplexere Zeitzonenlogik.
    CEST_OFFSET_SECONDS = 2 * 3600 # 2 Stunden für CEST

    current_time_cest_seconds = seconds_since_2000 + CEST_OFFSET_SECONDS

    # Konvertiere zurück in ein Tupel für die lokale Zeit (CEST)
    current_datetime_cest = utime.localtime(current_time_cest_seconds)

    print(f"Aktuelle CE(S)T-Uhrzeit (JJJJ-MM-TT HH:MM:SS): "
          f"{current_datetime_cest[0]:04d}-{current_datetime_cest[1]:02d}-{current_datetime_cest[2]:02d} "
          f"{current_datetime_cest[3]:02d}:{current_datetime_cest[4]:02d}:{current_datetime_cest[5]:02d}")

#MAIN --------------------------------
all_leds_off()
all_leds_on()
time.sleep(3)
all_leds_off()
connect_wifi()
time.sleep(3)
ntp_sync()
time.sleep(3)
get_utc_time()
time.sleep(10)
get_utc_time()
time.sleep(10)
