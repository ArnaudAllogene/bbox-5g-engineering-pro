#!/usr/bin/env python3

import fcntl
import json
import math
import os
import subprocess
import sys
import time
import urllib.request

from pathlib import Path
from datetime import datetime

os.umask(0o077)

ROOT = Path("/opt/bbox-engineering-pro")
BINARY = ROOT / "tools/speedtest/speedtest"
RESULTS = ROOT / "tools/speedtest/results"

VM_URL = (
    "http://127.0.0.1:8428"
    "/api/v1/import/prometheus"
)

SERVER_ID = 59243

RESULTS.mkdir(parents=True, exist_ok=True)


def send_metrics(lines):

    payload = ("\n".join(lines) + "\n").encode()

    request = urllib.request.Request(
        VM_URL,
        data=payload,
        method="POST",
        headers={"Content-Type": "text/plain"}
    )

    with urllib.request.urlopen(
        request, timeout=10
    ) as response:
        return response.status


def process_result(data):

    timestamp = datetime.fromisoformat(
        data["timestamp"].replace("Z", "+00:00")
    ).timestamp()

    ts = int(timestamp * 1000)

    ping = data["ping"]
    download = data["download"]
    upload = data["upload"]

    dl_latency = download["latency"]
    ul_latency = upload["latency"]

    values = {
        "download_mbps":
            download["bandwidth"] * 8 / 1e6,

        "upload_mbps":
            upload["bandwidth"] * 8 / 1e6,

        "idle_latency_ms":
            ping["latency"],

        "jitter_ms":
            ping["jitter"],

        "download_latency_ms":
            dl_latency["iqm"],

        "upload_latency_ms":
            ul_latency["iqm"],

        "download_jitter_ms":
            dl_latency["jitter"],

        "upload_jitter_ms":
            ul_latency["jitter"],

        "download_latency_max_ms":
            dl_latency["high"],

        "upload_latency_max_ms":
            ul_latency["high"],

        "bufferbloat_download_ms":
            dl_latency["iqm"] - ping["latency"],

        "bufferbloat_upload_ms":
            ul_latency["iqm"] - ping["latency"],

        "packet_loss_percent":
            data.get("packetLoss"),

        "download_bytes":
            download["bytes"],

        "upload_bytes":
            upload["bytes"],

        "total_bytes":
            download["bytes"] + upload["bytes"],

        "download_duration_seconds":
            download["elapsed"] / 1000,

        "upload_duration_seconds":
            upload["elapsed"] / 1000,

        "server_id":
            data["server"]["id"],

        "last_timestamp_seconds":
            timestamp,

        "last_attempt_timestamp_seconds":
            timestamp,

        "success": 1
    }

    lines = []

    for key, value in values.items():

        if isinstance(value, (int, float)):
            if math.isfinite(value):
                lines.append(
                    f"bbox_speedtest_{key} "
                    f"{value} {ts}"
                )

    status = send_metrics(lines)

    print(
        f"[OK] VictoriaMetrics HTTP {status}",
        flush=True
    )

    print(
        f"Download: {values['download_mbps']:.2f} Mbps"
    )

    print(
        f"Upload: {values['upload_mbps']:.2f} Mbps"
    )

    print(
        "Bufferbloat DL: "
        f"{values['bufferbloat_download_ms']:.2f} ms"
    )

    print(
        "Bufferbloat UL: "
        f"{values['bufferbloat_upload_ms']:.2f} ms"
    )

    print(
        f"Volume: {values['total_bytes']/1e6:.2f} MB"
    )

    return values


def run_speedtest():

    print("[INFO] Starting Speedtest", flush=True)

    result = subprocess.run(
        [
            "/usr/bin/timeout",
            "-k", "5s", "120s",
            str(BINARY),
            f"--server-id={SERVER_ID}",
            "--progress=no",
            "--format=json"
        ],
        capture_output=True,
        text=True,
        timeout=135,
        stdin=subprocess.DEVNULL
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Speedtest exit code {result.returncode}"
        )

    data = json.loads(result.stdout)

    # Conservation uniquement des champs techniques
    clean = {
        key: data[key]
        for key in [
            "timestamp", "ping",
            "download", "upload"
        ]
    }

    clean["packetLoss"] = data.get("packetLoss")

    clean["server"] = {
        "id": data["server"]["id"],
        "name": data["server"]["name"],
        "location": data["server"]["location"]
    }

    filename = RESULTS / (
        datetime.now().strftime(
            "speedtest-%Y%m%d-%H%M%S.json"
        )
    )

    filename.write_text(
        json.dumps(clean, indent=2)
    )

    print("[OK] Result saved:", filename)

    process_result(clean)


def main():

    with (RESULTS / ".speedtest.lock").open("a") as lock:

        try:
            fcntl.flock(
                lock,
                fcntl.LOCK_EX | fcntl.LOCK_NB
            )

        except BlockingIOError:
            print("[WARN] Another test is running")
            return 1

        importing = len(sys.argv) == 3 and sys.argv[1] == "--import"

        try:

            if importing:

                path = Path(sys.argv[2])

                data = json.loads(path.read_text())

                print("[INFO] Import:", path)

                process_result(data)

            elif len(sys.argv) == 1:

                run_speedtest()

            else:

                print("Usage: speedtest_collector.py [--import FILE]")
                return 2

        except Exception as error:

            print(
                "[ERROR]", type(error).__name__,
                str(error),
                flush=True
            )

            if not importing:
                try:

                    now = time.time()

                    send_metrics([
                        "bbox_speedtest_success 0",
                        "bbox_speedtest_last_attempt"
                        f"_timestamp_seconds {now}"
                    ])

                except Exception:
                    pass

            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
