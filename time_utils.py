# time_utils.py
import network
import utime
import ntptime
import machine

def connect_wlan(ssid, password):
    """Stellt eine WLAN-Verbindung her."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)

    max_wait = 20
    print('Warten auf WLAN-Verbindung...')
    while max_wait > 0:
        if wlan.isconnected():
            print('WLAN verbunden, IP-Adresse:', wlan.ifconfig()[0])
            return True
        max_wait -= 1
        utime.sleep(1)
    print('WLAN-Verbindung fehlgeschlagen.')
    return False

def sync_ntp_time():
    """Synchronisiert die RTC des Picos mit einem NTP-Server."""
    try:
        ntptime.settime()
        print("Uhrzeit erfolgreich mit NTP synchronisiert.")
        return True
    except Exception as e:
        print("Fehler beim Synchronisieren der Uhrzeit:", e)
        return False


def get_local_time_offset_seconds(year, month, day, hour, minute):
    """
    Berechnet den Zeitzonen-Offset für die EU (MESZ/MEZ) basierend auf dem Datum.
    Rückgabe in Sekunden (1 Stunde = 3600 Sekunden).
    """
    # Standard-Offset für Winterzeit (MEZ, UTC+1)
    offset_seconds = 1 * 3600

    # Direkte Zuweisung für die meisten Monate
    if month > 3 and month < 10:
        offset_seconds = 2 * 3600 # Sommerzeit (MESZ, UTC+2)
        return offset_seconds

    # Wenn der Monat März oder Oktober ist, muss die Umstellung geprüft werden
    if month == 3:
        # Finde den letzten Sonntag im März
        last_sunday_march = 0
        for d in range(31, 24, -1):
            try:
                weekday = utime.mktime((year, 3, d, 0, 0, 0, 0, 0))[6]
                if weekday == 6: # Sonntag
                    last_sunday_march = d
                    break
            except OSError:
                pass

        # Prüfe, ob die Umstellung bereits stattgefunden hat
        if day > last_sunday_march:
            offset_seconds = 2 * 3600 # Nach dem letzten Sonntag im März
        elif day == last_sunday_march and hour >= 2: # UTC-Stunde
            offset_seconds = 2 * 3600 # Umstellung ist um 02:00 Uhr MEZ, was 01:00 Uhr UTC ist
        else:
            offset_seconds = 1 * 3600 # Vor der Umstellung im März

    elif month == 10:
        # Finde den letzten Sonntag im Oktober
        last_sunday_october = 0
        for d in range(31, 24, -1):
            try:
                weekday = utime.mktime((year, 10, d, 0, 0, 0, 0, 0))[6]
                if weekday == 6: # Sonntag
                    last_sunday_october = d
                    break
            except OSError:
                pass

        # Prüfe, ob die Umstellung bereits stattgefunden hat
        if day < last_sunday_october:
            offset_seconds = 2 * 3600 # Vor dem letzten Sonntag im Oktober
        elif day == last_sunday_october and hour < 1: # UTC-Stunde
            offset_seconds = 2 * 3600 # Umstellung ist um 03:00 Uhr MESZ, was 01:00 Uhr UTC ist
        else:
            offset_seconds = 1 * 3600 # Nach der Umstellung im Oktober

    return offset_seconds

    is_summer_time = False
    # Prüfe, ob das Datum zwischen den Umstellungspunkten liegt
    if month > 3 and month < 10:
        is_summer_time = True
    elif month == 3 and day >= last_sunday_march:
        # Am letzten Sonntag im März: Umstellung um 02:00 Uhr MEZ (UTC+1 -> UTC+2)
        if day == last_sunday_march and hour < 2: # UTC-Stunde
             is_summer_time = False # Noch Winterzeit
        else:
             is_summer_time = True
    elif month == 10 and day < last_sunday_october:
        is_summer_time = True
    elif month == 10 and day == last_sunday_october:
        # Am letzten Sonntag im Oktober: Umstellung um 03:00 Uhr MESZ (UTC+2 -> UTC+1)
        # 3 Uhr MESZ ist 1 Uhr UTC
        if hour < 1: # UTC-Stunde
            is_summer_time = True
        else:
            is_summer_time = False # Winterzeit

    if is_summer_time:
        offset_seconds = 2 * 3600 # UTC+2 für Sommerzeit (MESZ)

    return offset_seconds


def get_current_local_time():
    """
    Gibt die aktuelle lokale Zeit (inkl. Sommer-/Winterzeit) als utime-Tupel zurück.
    (Jahr, Monat, Tag, Stunde, Minute, Sekunde, Wochentag, Jahrestag)
    """
    rtc = machine.RTC()
    current_utc_datetime = rtc.datetime()

    year, month, day, weekday_rtc, hour_utc, minute_utc, second_utc, microsecond_utc = current_utc_datetime

    # Die Stunde, die wir an get_local_time_offset_seconds übergeben, sollte die UTC-Stunde sein,
    # um die korrekte Umstellung am Umstellungstag zu ermitteln.
    offset = get_local_time_offset_seconds(year, month, day, hour_utc, minute_utc)

    utc_seconds = utime.mktime(current_utc_datetime[:7] + (0,)) # Millisekunden ignorieren
    local_seconds = utc_seconds + offset
    local_datetime = utime.localtime(local_seconds)
    return local_datetime