#!/bin/bash
set -e

# Asegurar que /data sea propiedad de www-data para que Nginx pueda leer
# y también que los scripts (que corren como root) puedan escribir.
# Damos permisos 755 a la carpeta y 644 a los archivos existentes.
chown -R www-data:www-data /data || true
chmod 755 /data
find /data -type f -exec chmod 644 {} \; 2>/dev/null || true

# Iniciar cron
cron -f &

# Iniciar Nginx
nginx -g "daemon off;"
