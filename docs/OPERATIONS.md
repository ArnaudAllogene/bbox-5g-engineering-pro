# Operations

## Health checks

```sh
sudo systemctl is-active bbox-collector bbox-network
sudo systemctl --failed --no-pager
sudo docker compose ps
curl -fsS http://127.0.0.1:8428/health
sudo journalctl -u bbox-collector -n 20 --no-pager
```

Radio freshness: `time()-last_over_time(bbox_collector_last_sample_timestamp_seconds[10m])`. Network: equivalent metric `bbox_net_collector_last_sample_timestamp_seconds`. Warning thresholds: >30 s radio, >45 s network; critical >120 s. Warning excludes critical. Grafana evaluates every 30 s. No external notifications verified.

Radio application watchdog exits after 120 s without valid CGI data; systemd retries after 60 s. Start limit 3 per 600 s may require manual recovery (`systemctl reset-failed` then start, only after diagnosis). Full Python hang and valid but frozen modem values are not covered. Do not confuse nominal startup with validated fault recovery.

Speedtest is optional and data-intensive. Timer disabled. Monitor disk usage, retention, CPU, memory, journal growth and collector restarts. Never expose Grafana or metric ingest ports to the Internet.
