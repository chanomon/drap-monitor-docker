FROM debian:bookworm-slim

# Instalar paquetes del sistema necesarios
RUN apt-get update && apt-get install -y \
    curl \
    jq \
    nginx \
    cron \
    python3 \
    python3-pip \
    python3-venv \
    # Dependencias para Cartopy
    libgeos-dev \
    libproj-dev \
    proj-bin \
    proj-data \
    # Dependencias para otras librerías (opcional pero seguro)
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Instalar paquetes Python
RUN pip3 install \
    matplotlib \
    numpy \
    cartopy \
    ephem \
    geopy \
    --break-system-packages

# Crear directorios
RUN mkdir -p /scripts /data /var/log/cron

# Copiar scripts y dar permisos
COPY scripts/ /scripts/
RUN chmod +x /scripts/*.sh /scripts/*.py

# Copiar página web a /data (raíz de Nginx)
COPY nginx/ /data/

# Configurar Nginx con root /data e index
RUN echo "server { listen 80; root /data; index index.html; }" > /etc/nginx/sites-enabled/default

# Copiar crontab
COPY crontab /etc/cron.d/proyecto-cron
RUN chmod 0644 /etc/cron.d/proyecto-cron && crontab /etc/cron.d/proyecto-cron

# Copiar entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80

CMD ["/entrypoint.sh"]
