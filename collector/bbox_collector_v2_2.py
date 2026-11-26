import json
import re
import time
import math
import getpass
import urllib.request

from datetime import datetime
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

BBOX_URL = "https://mabbox.bytel.fr/wan.htm"
VM_URL = "http://127.0.0.1:8428/api/v1/import/prometheus"

INTERVAL = 10


import os
import signal
from pathlib import Path

stop_requested = False

def request_stop(signum, frame):
    global stop_requested
    stop_requested = True

signal.signal(signal.SIGTERM, request_stop)
signal.signal(signal.SIGINT, request_stop)

credentials = os.environ.get("CREDENTIALS_DIRECTORY")

if credentials:
    password = (
        Path(credentials) / "bbox.password"
    ).read_text()
else:
    password = getpass.getpass("Mot de passe BBOX : ")


pending = []
last_sent = 0
last_radio = 0
RADIO_WATCHDOG_SECONDS = 120


def send_metrics(lines):
    payload = ("\n".join(lines) + "\n").encode()

    request = urllib.request.Request(
        VM_URL,
        data=payload,
        method="POST",
        headers={"Content-Type": "text/plain"}
    )

    with urllib.request.urlopen(request, timeout=5) as r:
        return r.status


def extract_json(source, name):
    pattern = r"\bvar\s+" + re.escape(name) + r"\s*=\s*"
    match = re.search(pattern, source)

    if not match:
        return None

    try:
        return json.JSONDecoder().raw_decode(
            source[match.end():]
        )[0]
    except ValueError:
        return None


def parse_radio(source):
    radio = extract_json(source, "mobile_info_data")
    tech = extract_json(source, "mobile_info_tech")
    traffic = extract_json(source, "wanTrafficStats")

    if not isinstance(radio, list):
        return []

    if not isinstance(tech, list):
        return []

    lines = []
    summary = []

    fields = {
        "RSRP": "rsrp_dbm",
        "RSRQ": "rsrq_db",
        "SINR": "sinr_db",
        "PCI": "pci",
        "EARFCN": "arfcn",
        "Bandwidth": "bandwidth_mhz",
        "ECGI": "ecgi",
        "TAC": "tac"
    }

    for technology, entries in zip(tech, radio):

        if technology not in ("LTE", "NR"):
            continue

        data = {
            item["name"]: item["value"]
            for item in entries
        }

        label = f'tech="{technology}"'

        for field, metric in fields.items():
            value = str(data.get(field, ""))
            value = value.replace("MHz", "").strip()

            try:
                number = float(value)

                if math.isfinite(number):
                    lines.append(
                        f"bbox_radio_{metric}"
                        f"{{{label}}} {number}"
                    )

            except ValueError:
                continue

        band = re.fullmatch(
            r"[bn](\d+)",
            str(data.get("Band", "")),
            re.I
        )

        if band:
            lines.append(
                f"bbox_radio_band"
                f"{{{label}}} {band.group(1)}"
            )

        summary.append(
            f"{technology}: "
            f"RSRP={data.get('RSRP')} "
            f"SINR={data.get('SINR')}"
        )

    if isinstance(traffic, dict):
        for key in (
            "rx_bytes", "tx_bytes",
            "rx_packets", "tx_packets"
        ):
            value = traffic.get(key)

            if isinstance(value, int) and value >= 0:
                lines.append(
                    f"bbox_wan_{key}_total {value}"
                )

    mode = re.search(
        r"var\s+currenttechnology\s*=\s*['\"]"
        r"([A-Za-z0-9]+)['\"]",
        source
    )

    if mode:
        lines.append(
            "bbox_network_mode_info"
            f'{{mode="{mode.group(1)}"}} 1'
        )

    if lines:
        lines.append("bbox_collector_up 1")
        lines.append(
            f"bbox_collector_last_sample_timestamp_seconds "
            f"{time.time()}"
        )

    print(" | ".join(summary), flush=True)

    return lines


def on_response(response):
    global pending, last_radio

    path = urlsplit(response.url).path

    if path != "/cgi/cgi_mobile_lte.js":
        return

    if response.status != 200:
        return

    try:
        metrics = parse_radio(response.text())

        if metrics:
            pending = metrics
            last_radio = time.monotonic()

    except Exception:
        print("[WARN] Reponse CGI non exploitable",
              flush=True)


with sync_playwright() as p:

    browser = p.chromium.launch(
        headless=True,
        args=[
            "--host-resolver-rules=MAP mabbox.bytel.fr 192.168.1.1"
        ]
    )
    context = browser.new_context()
    page = context.new_page()

    page.set_default_timeout(20000)
    page.on("response", on_response)

    try:
        print("[INFO] Connexion BBOX", flush=True)

        page.goto(BBOX_URL, wait_until="load")

        field = page.locator("#ui_pws")

        if field.count() > 0:
            field.click()
            field.fill("")
            field.press_sequentially(password, delay=80)
            field.press("Tab")
            page.locator("#loginButton").click()

        del password

        page.wait_for_function(
            """() =>
            Array.isArray(window.mobile_info_data_lte)
            && window.wanTrafficStats
            """,
            timeout=45000
        )

        print("[OK] Session BBOX active", flush=True)
        print("[INFO] Collecte continue", flush=True)

        watchdog_started = time.monotonic()

        print("[INFO] Radio watchdog enabled: 120s",
              flush=True)

        while not stop_requested:

            page.wait_for_timeout(1000)
            now = time.monotonic()

            if stop_requested:
                break

            reference = max(last_radio, watchdog_started)
            radio_age = now - reference

            if radio_age >= RADIO_WATCHDOG_SECONDS:
                print(
                    f"[WATCHDOG] No valid radio data "
                    f"for {radio_age:.1f}s. Restart required.",
                    flush=True
                )
                raise RuntimeError("Radio watchdog timeout")

            if page.locator("#ui_pws").is_visible():
                send_metrics(["bbox_collector_up 0"])
                print("[ERROR] Session expiree", flush=True)
                break

            if now - last_sent >= INTERVAL:

                if pending and now - last_radio <= 30:
                    status = send_metrics(pending)
                    pending = []

                    print(
                        datetime.now().isoformat(
                            timespec="seconds"
                        ),
                        "VictoriaMetrics HTTP", status,
                        flush=True
                    )
                else:
                    send_metrics(["bbox_collector_up 0"])
                    print("[WARN] Pas de nouvelle mesure",
                          flush=True)

                last_sent = now

    except KeyboardInterrupt:
        print("\n[INFO] Arret manuel")

    finally:
        try:
            send_metrics(["bbox_collector_up 0"])
        except Exception:
            pass

        try:
            context.close()
        except Exception:
            pass

        try:
            browser.close()
        except Exception:
            pass
