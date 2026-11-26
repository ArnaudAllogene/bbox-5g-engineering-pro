#!/bin/bash

BBOX_URL="https://mabbox.bytel.fr/wan.htm"
VM_URL="http://127.0.0.1:8428/health"

echo "[READINESS] Verification des dependances"

for attempt in $(seq 1 30); do

    bbox_status=$(curl -4 -s \
        --resolve mabbox.bytel.fr:443:192.168.1.1 \
        -o /dev/null \
        -w '%{http_code}' \
        --connect-timeout 3 \
        --max-time 5 \
        "$BBOX_URL" || true)

    vm_status=$(curl -fsS \
        --connect-timeout 2 \
        --max-time 3 \
        "$VM_URL" 2>/dev/null || true)

    if [[ "$bbox_status" =~ ^(200|302|403)$ ]] \
       && [[ "$vm_status" == "OK" ]]; then

        echo "[OK] BBOX IPv4 HTTPS : $bbox_status"
        echo "[OK] VictoriaMetrics : $vm_status"
        echo "[OK] Dependances disponibles"
        exit 0

    fi

    echo "[WAIT] Tentative $attempt/30"
    echo "[WAIT] BBOX=$bbox_status VM=$vm_status"

    sleep 5
done

echo "[ERROR] Dependances indisponibles"
exit 1
