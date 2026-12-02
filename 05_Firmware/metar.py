"""Configuration, NOAA response handling, and display rules."""

VERSION = "1.0.0"
MAX_AIRPORTS = 50
BANKS = ("A", "B", "C", "D")
BANK_PINS = (21, 22, 19, 23)
MODES = ("live", "demo", "diagnostic")
PIXEL_IDLE_MA = 2
PIXEL_FULL_RGB_MA = 60
STORM_COLOR = (255, 120, 0)
BATCH_SIZE = 10
REQUEST_TIMEOUT = 10
RATE_LIMIT_BACKOFF = 300
FUTURE_TOLERANCE = 300
ENDPOINT = "https://aviationweather.gov/api/site/metar"
HEADERS = {"User-Agent": "METAR-Controller/" + VERSION, "Accept": "application/json"}

OFF = (0, 0, 0)
COLORS = {
    "VFR": (0, 255, 0),
    "MVFR": (0, 0, 255),
    "IFR": (255, 0, 0),
    "LIFR": (255, 0, 255),
}


def bounded_int(get_setting, name, default, low, high):
    value = get_setting(name, default)
    if type(value) is not int or not low <= value <= high:
        raise ValueError("{} must be an integer from {} to {}".format(name, low, high))
    return value


def wifi_settings(get_setting):
    ssid = get_setting("METAR_WIFI_SSID")
    password = get_setting("METAR_WIFI_PASSWORD")
    if not isinstance(ssid, str) or not ssid.strip():
        raise ValueError("Set METAR_WIFI_SSID in settings.toml")
    if not isinstance(password, str):
        raise ValueError("Set METAR_WIFI_PASSWORD in settings.toml")
    return ssid, password


def station_ids(airports):
    if not isinstance(airports, str):
        raise ValueError("METAR_AIRPORTS must be a comma-separated string")
    if not airports.strip():
        return ()
    stations = tuple(item.strip() for item in airports.split(","))
    if len(stations) > MAX_AIRPORTS:
        raise ValueError("Configure at most 50 airports")
    for station in stations:
        if len(station) != 4 or any(
            char not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
            for char in station
        ):
            raise ValueError("Every airport ID must be four ASCII letters or digits")
    stations = tuple(station.upper() for station in stations)
    if len(set(stations)) != len(stations):
        raise ValueError("Airport IDs must be unique")

    return stations


def load_config(get_setting):
    # A pre-1.0 configuration has only METAR_AIRPORTS and uses GPIO 21.
    bank_values = [get_setting("METAR_BANK_" + bank) for bank in BANKS]
    if all(value is None for value in bank_values):
        bank_values[0] = get_setting("METAR_AIRPORTS", "")
    banks = tuple(station_ids("" if value is None else value) for value in bank_values)
    stations = tuple(station for bank in banks for station in bank)
    if not 1 <= len(stations) <= MAX_AIRPORTS:
        raise ValueError("Configure 1 to 50 airports across all banks")
    if len(set(stations)) != len(stations):
        raise ValueError("Airport IDs must be unique across banks")

    mode = get_setting("METAR_MODE", "live")
    if mode not in MODES:
        raise ValueError("METAR_MODE must be live, demo, or diagnostic")
    diagnostic_bank = get_setting("METAR_TEST_BANK", "A")
    if diagnostic_bank not in BANKS:
        raise ValueError("METAR_TEST_BANK must be A, B, C, or D")
    test_pixel = bounded_int(get_setting, "METAR_TEST_PIXEL", 0, 0, MAX_AIRPORTS)
    test_bank = BANKS.index(diagnostic_bank)
    if mode == "diagnostic" and (not banks[test_bank] or test_pixel > len(banks[test_bank])):
        raise ValueError("The diagnostic bank and pixel must be assigned")

    return {
        "banks": banks,
        "stations": stations,
        "interval": bounded_int(get_setting, "METAR_POLL_SECONDS", 300, 60, 900),
        "max_age": bounded_int(get_setting, "METAR_MAX_AGE_MINUTES", 120, 30, 360) * 60,
        "brightness": bounded_int(get_setting, "METAR_BRIGHTNESS_PERCENT", 15, 1, 100),
        "budget": bounded_int(get_setting, "METAR_LED_BUDGET_MA", 1000, 200, 3000),
        "storm": bool(bounded_int(get_setting, "METAR_THUNDERSTORMS", 0, 0, 1)),
        "mode": mode,
        "test_bank": test_bank,
        "test_pixel": test_pixel,
    }


def load_settings(get_setting):
    """Read settings in the original baseline format."""
    ssid, password = wifi_settings(get_setting)
    config = load_config(get_setting)
    return (ssid, password, config["stations"], config["interval"],
            config["max_age"], config["brightness"] / 100)


def output_percent(config):
    count = len(config["stations"])
    remaining = config["budget"] - count * PIXEL_IDLE_MA
    return min(config["brightness"], remaining * 100 // (count * PIXEL_FULL_RGB_MA))


def estimated_current_ma(config):
    count = len(config["stations"])
    return count * PIXEL_IDLE_MA + (count * PIXEL_FULL_RGB_MA * output_percent(config) + 99) // 100


def demo_reports(stations, now, scenario="normal", max_age=7200):
    categories = ("VFR", "MVFR", "IFR", "LIFR")
    reports = {}
    for index, station in enumerate(stations):
        if scenario == "missing" and index % 4 == 0:
            continue
        observed = now - max_age if scenario == "expired" and index % 4 == 0 else now
        reports[station] = (observed, COLORS[categories[index % 4]], index % 7 == 2)
    return reports


def diagnostic_frame(config):
    frame = [OFF] * len(config["stations"])
    bank = config["test_bank"]
    start = sum(len(group) for group in config["banks"][:bank])
    count = len(config["banks"][bank])
    pixel = config["test_pixel"]
    if 0 < pixel <= count:
        frame[start + pixel - 1] = (255, 255, 255)
    elif pixel == 0:
        for index in range(start, start + count):
            frame[index] = (255, 255, 255)
    return frame


def latest_reports(payload, stations, now):
    """Keep only the latest observation for each requested station."""
    if not isinstance(payload, list):
        raise ValueError("Expected a METAR JSON array")

    reports = {}
    for row in payload:
        if not isinstance(row, dict):
            continue
        station = row.get("icaoId")
        observed = row.get("obsTime")
        if station not in stations or type(observed) is not int:
            continue
        if not 0 < observed <= now + FUTURE_TOLERANCE:
            continue
        previous = reports.get(station)
        if previous is None or observed > previous[0]:
            category = row.get("fltCat")
            color = COLORS.get(category, OFF) if isinstance(category, str) else OFF
            weather = row.get("wxString")
            thunderstorm = isinstance(weather, str) and any(
                code.lstrip("+-").startswith(("TS", "VCTS")) for code in weather.upper().split()
            )
            reports[station] = (observed, color, thunderstorm)
    return reports


def pixel_frame(stations, reports, now, max_age, flash_storm=False):
    frame = []
    for station in stations:
        report = reports.get(station)
        if report and -FUTURE_TOLERANCE <= now - report[0] < max_age:
            if flash_storm and report[1] != OFF and report[2]:
                frame.append(STORM_COLOR)
            else:
                frame.append(report[1])
        else:
            frame.append(OFF)
    return frame


def poll(get, stations, clock, wait, log):
    """Fetch a fresh snapshot. Failed batches contribute no reports."""
    reports = {}
    for start in range(0, len(stations), BATCH_SIZE):
        if start:
            wait(1)
        batch = stations[start : start + BATCH_SIZE]
        url = ENDPOINT + "?ids=" + ",".join(batch) + "&format=json"
        try:
            with get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT, allow_redirects=False) as response:
                status = response.status_code
                if status == 429:
                    log("NOAA rate limited the poll (HTTP 429)")
                    return reports, RATE_LIMIT_BACKOFF
                if status == 200:
                    reports.update(latest_reports(response.json(), batch, clock()))
                elif status != 204:
                    log("NOAA returned HTTP {} for {}".format(status, ",".join(batch)))
        except (OSError, RuntimeError, ValueError) as error:
            log("METAR request failed for {} ({})".format(",".join(batch), type(error).__name__))
    return reports, 0
