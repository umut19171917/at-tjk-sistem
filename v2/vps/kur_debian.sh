#!/usr/bin/env bash
set -euo pipefail

HEDEF="${1:-/opt/at_v2}"
PORT="${2:-8060}"
KULLANICI="${3:-atv2}"

echo "=== TJK Altili v2 — Izole Debian VPS Kurulumu ==="
echo "Hedef klasor: $HEDEF · Kullanici: $KULLANICI · Dinleme: 127.0.0.1:$PORT"

# 0) Ayri sistem kullanicisi
if ! id "$KULLANICI" >/dev/null 2>&1; then
  useradd --system --no-create-home --shell /usr/sbin/nologin "$KULLANICI"
  echo "OK: Sistem kullanicisi olusturuldu ($KULLANICI)."
fi

# 1) Port cakisma kontrolu (mevcut sistemleri korumak icin)
if command -v ss >/dev/null 2>&1 && ss -tln | grep -qE ":${PORT}\b"; then
  echo "HATA: Port ${PORT} zaten kullanimda! Mevcut sisteme dokunmamak icin durduruldu."
  echo "Baska bir port verin: $0 $HEDEF 8766"
  exit 1
fi

# 2) TJK erisim on kontrolu (TR saatiyle)
YMD="$(TZ=Europe/Istanbul date +%Y%m%d)"
if ! curl -fsS --max-time 10 "https://ebayi.tjk.org/s/d/program/${YMD}/yarislar.json" >/dev/null; then
  echo "HATA: Bu VPS IP'sinden ebayi.tjk.org erisimi basarisiz! Kurulum durduruldu."
  exit 1
fi
echo "OK: ebayi.tjk.org erisimi dogrulandi ($YMD)."

# 3) Izole sanal ortam
python3 -m venv "$HEDEF/.venv"
"$HEDEF/.venv/bin/pip" install --upgrade pip -q
"$HEDEF/.venv/bin/pip" install -r "$HEDEF/requirements.txt" -q
echo "OK: Python bagimliliklari izole .venv icine kuruldu."

# 4) Model onbellek (yoksa egit) ve ilk panel
if [ ! -f "$HEDEF/veri/model_onbellek.pkl" ]; then
  "$HEDEF/.venv/bin/python" "$HEDEF/kod/model_altili.py" --egit
else
  echo "OK: Mevcut model_onbellek.pkl korundu."
fi
"$HEDEF/.venv/bin/python" "$HEDEF/kod/panel_altili.py" --html
chown -R "$KULLANICI:$KULLANICI" "$HEDEF"

# 5) Systemd servis + 5 dk zamanlayici (TZ=Europe/Istanbul, ayri kullanici, 127.0.0.1)
cat >/etc/systemd/system/at-v2-takip.service <<EOF
[Unit]
Description=TJK Altili v2 Takip Gecisi
After=network-online.target

[Service]
Type=oneshot
User=$KULLANICI
Group=$KULLANICI
Environment=TZ=Europe/Istanbul
WorkingDirectory=$HEDEF
ExecStart=$HEDEF/.venv/bin/python $HEDEF/kod/takip_altili.py --once
EOF

cat >/etc/systemd/system/at-v2-takip.timer <<EOF
[Unit]
Description=TJK Altili v2 Her 5 Dakikada Bir

[Timer]
OnBootSec=1min
OnUnitActiveSec=5min
Persistent=true

[Install]
WantedBy=timers.target
EOF

cat >/etc/systemd/system/at-v2-panel.service <<EOF
[Unit]
Description=TJK Altili v2 Sade Web Paneli
After=network-online.target

[Service]
Type=simple
User=$KULLANICI
Group=$KULLANICI
Environment=TZ=Europe/Istanbul
WorkingDirectory=$HEDEF
ExecStart=$HEDEF/.venv/bin/python $HEDEF/kod/panel_altili.py --serve --host 127.0.0.1 --port $PORT
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now at-v2-takip.timer
systemctl enable --now at-v2-panel.service

echo "=== KURULUM TAMAM ==="
echo "Yerel panel: http://127.0.0.1:${PORT}/"
echo "Durum: systemctl status at-v2-takip.timer at-v2-panel.service"
