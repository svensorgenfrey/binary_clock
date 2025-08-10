import machine
import utime
from time_utils import connect_wlan, sync_ntp_time, get_current_local_time, get_local_time_offset_seconds

# --- Konfiguration ---
SSID = 'XDataHub'
PASSWORD = 'Vd5zeX4vmByLu6ybUFnQDS&sgsqecK'

# LED-Pins für die Stundenanzeige (6 LEDs, von LSB zu MSB)
HOUR_PINS = [20, 16, 14, 12, 10, 8]
hour_leds = []

# LED-Pins für die Minutenanzeige (5 LEDs, von LSB zu MSB)
MINUTE_PINS = [24, 27, 29, 32, 34]
minute_leds = []

# Fehler-LEDs
WLAN_ERROR_LED_PIN = 20
NTP_ERROR_LED_PIN = 16

last_ntp_sync_hour = -1 # Stunde der letzten erfolgreichen NTP-Synchronisation
last_displayed_minute = -1 # Speichert die zuletzt angezeigte Minute

# --- Initialisierung der LEDs ---
def setup_leds():
    """Initialisiert alle LEDs als Ausgänge und schaltet sie aus."""
    global hour_leds, minute_leds
    for pin_num in HOUR_PINS:
        led = machine.Pin(pin_num, machine.Pin.OUT)
        hour_leds.append(led)
        led.value(0)
    for pin_num in MINUTE_PINS:
        led = machine.Pin(pin_num, machine.Pin.OUT)
        minute_leds.append(led)
        led.value(0)

def blink_all_leds(duration_ms):
    """Schaltet alle LEDs für eine Dauer ein und dann aus."""
    all_pins = HOUR_PINS + MINUTE_PINS
    all_leds = [machine.Pin(p, machine.Pin.OUT) for p in all_pins]
    for led in all_leds:
        led.value(1)
    utime.sleep_ms(duration_ms)
    for led in all_leds:
        led.value(0)

# --- Funktionen zur LED-Anzeige ---
def display_binary_on_leds(number, led_list):
    """Zeigt eine Binärzahl auf einer Liste von LEDs an."""
    num_leds = len(led_list)
    for i in range(num_leds):
        bit_value = (number >> i) & 1
        led_list[i].value(bit_value)

def display_time_on_leds(hour, minute):
    """Zeigt Stunde und Minute auf den zugeordneten LED-Gruppen an."""
    # Stundenanzeige (max. 59, 6 LEDs, 64 Werte)
    display_binary_on_leds(hour, hour_leds)
    # Minutenanzeige (max. 59, 5 LEDs, 32 Werte)
    display_binary_on_leds(minute, minute_leds)

# --- WLAN- und NTP-Logik ---
def connect_and_sync():
    """Versucht, sich mit WLAN zu verbinden und die Uhrzeit zu synchronisieren."""
    error_led_wlan = machine.Pin(WLAN_ERROR_LED_PIN, machine.Pin.OUT)
    error_led_ntp = machine.Pin(NTP_ERROR_LED_PIN, machine.Pin.OUT)
    error_led_wlan.value(0)
    error_led_ntp.value(0)

    if not connect_wlan(SSID, PASSWORD):
        error_led_wlan.value(1)
        print("WLAN-Verbindung fehlgeschlagen. WLAN-LED leuchtet.")
        return False
    
    if not sync_ntp_time():
        error_led_ntp.value(1)
        print("NTP-Synchronisation fehlgeschlagen. NTP-LED leuchtet.")
        return False
    
    return True

# --- Hauptprogramm-Schleife ---
if __name__ == '__main__':
    
    # 1. Startsequenz
    setup_leds()
    blink_all_leds(3000) # Leuchtet 3 Sekunden lang
    
    # 2. WLAN-Verbindung und NTP-Sync beim Start
    if not connect_and_sync():
        print("Startfehler: Bitte manuell überprüfen.")
    
    while True:
        # 3. Aktualisierung der Uhrzeit alle 5 Sekunden
        local_time = get_current_local_time()
        current_hour, current_minute, current_second = local_time[3], local_time[4], local_time[5]
        
        # Nur aktualisieren, wenn sich die Minute geändert hat
        if current_minute != last_displayed_minute:
            display_time_on_leds(current_hour, current_minute)
            last_displayed_minute = current_minute
            print(f"Aktuelle Zeit: {current_hour:02d}:{current_minute:02d}:{current_second:02d}")

        # 4. NTP-Sync-Routine
        current_year, current_month, current_day, _, _, _, _, _ = local_time
        offset = get_local_time_offset_seconds(current_year, current_month, current_day, current_hour, current_minute)
        
        is_summer_time = (offset == 2 * 3600)
        
        # Sync-Zeitpunkt: 03:05 Uhr in Sommerzeit, 02:05 Uhr in Normalzeit
        sync_hour = 3 if is_summer_time else 2
        
        # Führe Sync nur einmalig pro Tag durch
        if current_hour == sync_hour and current_minute == 5 and current_hour != last_ntp_sync_hour:
            print("Täglicher NTP-Sync gestartet...")
            # 5. NTP-Sync mit Fehlerbehandlung
            if connect_and_sync():
                last_ntp_sync_hour = current_hour
            else:
                print("Fehler beim täglichen NTP-Sync. Versuche erneute Verbindung beim nächsten Durchlauf.")

        utime.sleep(5)