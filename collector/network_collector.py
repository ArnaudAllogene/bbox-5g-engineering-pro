#!/usr/bin/env python3

import concurrent.futures
import math
import os
import re
import signal
import statistics
import subprocess
import threading
import time
import urllib.request

from datetime import datetime

VM_URL = (
    "http://127.0.0.1:8428"
    "/api/v1/import/prometheus"
)

INTERVAL = 15
PACKET_COUNT = 10

TARGETS = {
    "bbox": "192.168.1.1",
    "cloudflare": "1.1.1.1",
    "google": "8.8.8.8",
    "quad9": "9.9.9.9"
}

STOP = threading.Event()


def request_stop(signum, frame):
    STOP.set()


signal.signal(signal.SIGTERM, request_stop)
signal.signal(signal.SIGINT, request_stop)


def send_metrics(lines):

    payload = ("\n".join(lines) + "\n").encode()

    request = urllib.request.Request(
        VM_URL,
        data=payload,
        method="POST",
        headers={"Content-Type": "text/plain"}
    )

    with urllib.request.urlopen(
        request, timeout=5
    ) as response:
        return response.status


def probe(name, address):

    labels = (
        f'target="{name}",'
        f'address="{address}"'
    )

    metrics = []

    def add(metric, value):

        if math.isfinite(value):
            metrics.append(
                f"bbox_net_{metric}"
                f"{{{labels}}} {value}"
            )

    try:

        result = subprocess.run(
            [
                "/usr/bin/ping",
                "-4", "-n",
                "-c", str(PACKET_COUNT),
                "-i", "0.5",
                "-W", "2",
                "-w", "10",
                address
            ],
            capture_output=True,
            text=True,
            timeout=12,
            env={**os.environ, "LC_ALL": "C"}
        )

        if result.returncode not in (0, 1):
            raise RuntimeError("Ping execution failed")

        summary = re.search(
            r"(\d+) packets transmitted,\s*"
            r"(\d+) (?:packets )?received",
            result.stdout
        )

        if not summary:
            raise RuntimeError(
                "Ping statistics unavailable"
            )

        sent = int(summary.group(1))
        received = int(summary.group(2))

        if sent <= 0:
            raise RuntimeError("No packets sent")

        loss = 100 * (sent - received) / sent

        samples = {}

        for seq, rtt in re.findall(
            r"icmp_seq=(\d+).*?"
            r"time=([\d.]+)\s*ms",
            result.stdout
        ):
            samples.setdefault(int(seq), float(rtt))

        ordered = sorted(samples.items())
        rtts = [rtt for _, rtt in ordered]

        add("probe_error", 0)
        add("probe_success", int(received > 0))
        add("packets_sent", sent)
        add("packets_received", received)
        add("packet_loss_percent", loss)

        if rtts:

            add("rtt_min_ms", min(rtts))
            add("rtt_avg_ms", statistics.mean(rtts))
            add("rtt_max_ms", max(rtts))
            add("rtt_mdev_ms", statistics.pstdev(rtts))

            variations = [
                abs(b[1] - a[1])
                for a, b in zip(ordered, ordered[1:])
                if b[0] == a[0] + 1
            ]

            if variations:
                add(
                    "jitter_ms",
                    statistics.mean(variations)
                )

            message = (
                f"{name}: "
                f"RTT={statistics.mean(rtts):.2f}ms "
                f"LOSS={loss:.1f}%"
            )

        else:

            message = (
                f"{name}: NO RTT LOSS={loss:.1f}%"
            )

    except Exception as error:

        metrics = []
        add("probe_error", 1)

        message = (
            f"{name}: PROBE ERROR "
            f"{type(error).__name__}"
        )

    add("last_probe_timestamp_seconds", time.time())

    return metrics, message


print("[INFO] Network Collector started", flush=True)

try:

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=len(TARGETS)
    ) as executor:

        while not STOP.is_set():

            started = time.monotonic()

            futures = [
                executor.submit(probe, name, address)
                for name, address in TARGETS.items()
            ]

            lines = []
            messages = []

            for future in futures:

                metrics, message = future.result()
                lines.extend(metrics)
                messages.append(message)

            lines.append("bbox_net_collector_up 1")

            lines.append(
                "bbox_net_collector_last_sample"
                f"_timestamp_seconds {time.time()}"
            )

            try:

                status = send_metrics(lines)

                print(
                    datetime.now().isoformat(
                        timespec="seconds"
                    ),
                    "|".join(messages),
                    f"| VictoriaMetrics HTTP {status}",
                    flush=True
                )

            except Exception as error:

                print(
                    "[WARN] VictoriaMetrics:",
                    type(error).__name__,
                    flush=True
                )

            STOP.wait(
                max(0, INTERVAL -
                    (time.monotonic() - started))
            )

finally:

    try:
        send_metrics(["bbox_net_collector_up 0"])
    except Exception:
        pass

    print("[INFO] Network Collector stopped", flush=True)
