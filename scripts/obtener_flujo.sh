#!/bin/bash

DATA_DIR="/data"
FLUX_FILE="$DATA_DIR/ultimo_flujo.txt"
STATUS_FILE="$DATA_DIR/ultimo_status.txt"

URL="https://services.swpc.noaa.gov/json/goes/primary/xrays-1-day.json"

TEMP_JSON=$(mktemp)
HTTP_CODE=$(curl -s -w "%{http_code}" -o "$TEMP_JSON" "$URL")

write_status() {
    echo "$1" > "$STATUS_FILE"
    chown www-data:www-data "$STATUS_FILE" 2>/dev/null || true
    chmod 644 "$STATUS_FILE" 2>/dev/null || true
}

if [ "$HTTP_CODE" -eq 200 ]; then
    TIMESTAMP=$(jq -r '.[] | select(.energy=="0.1-0.8nm") | .time_tag' "$TEMP_JSON" | tail -n1)
    FLUX=$(jq -r '.[] | select(.energy=="0.1-0.8nm") | .flux' "$TEMP_JSON" | tail -n1)

    if [ -n "$TIMESTAMP" ] && [ -n "$FLUX" ]; then
        echo "${TIMESTAMP}|${FLUX}" > "$FLUX_FILE"
        chown www-data:www-data "$FLUX_FILE" 2>/dev/null || true
        chmod 644 "$FLUX_FILE" 2>/dev/null || true
        write_status "200 OK - Datos actualizados correctamente"
    else
        write_status "200 OK - Datos incompletos"
    fi
else
    case $HTTP_CODE in
        000) write_status "000 - Error de conexión" ;;
        404) write_status "404 - Recurso no encontrado" ;;
        500) write_status "500 - Error interno del servidor" ;;
        *)   write_status "$HTTP_CODE - Error HTTP desconocido" ;;
    esac
fi

rm -f "$TEMP_JSON"
