#!/bin/sh
# Read-only preflight; no secrets, network calls, service mutations or installs.
set -eu
port=${1:-8872}
case "$port" in
  ''|*[!0-9]*) echo "Invalid port"; exit 2 ;;
esac
if [ "$port" -lt 1024 ] || [ "$port" -gt 65535 ] || [ "$port" -eq 8870 ] || [ "$port" -eq 8871 ]; then
  echo "Invalid or reserved pilot port"; exit 2
fi

echo "PILOT_PORT=$port"
if command -v ss >/dev/null 2>&1; then
  listeners=$(ss -H -ltn "sport = :$port") || { echo "PORT_STATUS=UNKNOWN"; exit 1; }
  if [ -n "$listeners" ]; then echo "PORT_STATUS=OCCUPIED"; else echo "PORT_STATUS=FREE"; fi
else
  echo "PORT_STATUS=UNKNOWN (ss unavailable)"
fi

if command -v python3 >/dev/null 2>&1; then
  python3 -c 'import sys, importlib.util; print("PYTHON=" + ".".join(map(str, sys.version_info[:3]))); print("VENV_MODULE=" + str(importlib.util.find_spec("venv") is not None)); print("PYTHON_3_12_OR_NEWER=" + str(sys.version_info >= (3, 12)))'
else
  echo "PYTHON=UNAVAILABLE"
fi
if [ -r /proc/meminfo ]; then awk '/^MemAvailable:/ {print "MEM_AVAILABLE_MIB=" int($2/1024)}' /proc/meminfo; fi
if [ -e /opt/mcp-gateway-pilot ]; then echo "PILOT_DIR=EXISTS"; else echo "PILOT_DIR=ABSENT"; fi
if [ -e /etc/mcp-gateway/pilot.env ]; then echo "PILOT_ENV=EXISTS"; else echo "PILOT_ENV=ABSENT"; fi
if command -v getent >/dev/null 2>&1 && getent passwd mcp-gateway >/dev/null; then
  echo "PILOT_USER=EXISTS"
else
  echo "PILOT_USER=NOT_FOUND_OR_UNKNOWN"
fi
if command -v systemctl >/dev/null 2>&1; then
  systemctl show mcp-gateway-pilot.service -p LoadState -p ActiveState 2>/dev/null || echo "PILOT_UNIT=UNKNOWN"
else
  echo "PILOT_UNIT=UNKNOWN"
fi
if command -v tunnel-client-runtime >/dev/null 2>&1; then
  echo "TUNNEL_RUNTIME=AVAILABLE_ON_PATH"
else
  echo "TUNNEL_RUNTIME=NOT_FOUND_ON_PATH"
fi
echo "TUNNEL_CAPACITY_AND_DEPLOYED_REVISIONS=OWNER_CHECK_REQUIRED"
