# ☀️ drap-monitor-docker
This is a NOAA radio affectation prediction model due to Solar activity (only the xray component) monitor and dockerized.

[![NOAA](https://img.shields.io/badge/Data-NOAA_SWPC-green)](https://www.swpc.noaa.gov/)


**Automated global monitor for radio affectations due to solar X-ray flux** that fetches real-time data from NOAA's GOES satellites, generates **DRAP (D-Region Absorption Predictions)** maps, and serves them via a lightweight Nginx dashboard with auto-refresh.

I implemented this DRAP model from scratch based on NOAA documentation.


## 🚀 Features

- 📡 **Real-time data**: Fetches soft X-ray flux (0.1–0.8 nm) from the [NOAA SWPC API](https://services.swpc.noaa.gov/json/goes/primary/xrays-1-day.json) every 15 minutes.
- 🗺️ **DRAP maps**: Generates global absorption maps using `cartopy` and `matplotlib`, showing affected frequencies (5–40 MHz).
- 🌐 **Web dashboard**: Serves the latest plot via Nginx with auto-refresh every 30 seconds.
- 🐳 **Dockerized**: Single-container deployment with `cron` scheduling — just run `docker compose up`.
- 📊 **Status tracking**: Displays the last HTTP status code from NOAA’s API for transparency.

---

## 📦 Quick Start

### Prerequisites
- [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) installed.

### Installation

```bash
git clone https://github.com/chanomon/solar-drap-monitor.git
cd solar-drap-monitor
docker compose up -d --build
```
Then open your browser at ```http://localhost:8080```.

## 📁 Project Structure
```text
.
├── docker-compose.yml       # Service orchestration
├── Dockerfile               # Container build definition
├── entrypoint.sh            # Starts cron & Nginx inside the container
├── crontab                  # Cron schedule (fetch at :00, plot at :01)
├── scripts/
│   ├── obtener_flujo.sh     # Fetches flux from NOAA (runs via cron)
│   └── plot_xray_parameter.py  # Generates DRAP map (runs via cron)
├── nginx/
│   └── index.html           # Web dashboard with autorefresh
└── data/                    # Persistent volume (optional)
    ├── ultimo_flujo.txt     # Last valid timestamp|flux pair
    ├── ultimo_status.txt    # Last HTTP status code
    └── last_plot.png        # Latest generated DRAP map
```
## 🔧 How It Works
1. Cron triggers obtener_flujo.sh every 15 minutes at :00:

   - Queries NOAA’s API.

   - On success (HTTP 200), writes timestamp|flux to /data/ultimo_flujo.txt.

   - Always writes the HTTP status to /data/ultimo_status.txt.

2. Cron triggers plot_xray_parameter.py every 15 minutes at :01:

   - Reads the last valid timestamp|flux (falls back to defaults if missing).

   - Computes the subsolar point using ephem.

   - Generates a DRAP map with cartopy and matplotlib.

   - Saves the plot as /data/last_plot.png.

3. Nginx serves everything from /data:

   - index.html auto-refreshes the image every 30 seconds.

   - Shows the latest HTTP status code (polled every 10 seconds).

## 🧪 Example Output
<img width="458" height="255" alt="WhatsApp Image 2026-07-10 at 11 51 53 PM" src="https://github.com/user-attachments/assets/f08f5070-9f9a-4ebd-8d16-5a3a2fc267ce" />


## 🛠️ Customization
- Change polling frequency: Edit crontab (e.g., */5 * * * * for every 5 minutes).

- Modify the DRAP model: Tweak parameters inside plot_xray_parameter.py.

- Adjust the dashboard style: Edit nginx/index.html (HTML/CSS/JavaScript).


🙏 Acknowledgments
- Data provided by NOAA Space Weather Prediction Center.

- Built with Cartopy, Matplotlib, and Ephem.

