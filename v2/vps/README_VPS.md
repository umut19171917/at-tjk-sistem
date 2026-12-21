# TJK Altılı v2 — Debian VPS Taşıma ve İzole Kurulum Rehberi

Bu paket mevcut VPS'inizdeki başka hiçbir sisteme, Python ortamına veya porta dokunmadan `/opt/at_v2` altında tamamen izole çalışır.

## 1. Yalnız Üretim Dosyalarını Windows'tan VPS'e Gönderme (~10,2 MB)
Geçmiş araştırma/test betiklerini ve 23 MB'lık `faz0_ham_cache.pkl` dosyasını taşımanıza gerek yoktur. Windows PowerShell'de `at\` klasöründeyken şu komutla yalnız üretim çekirdeğini VPS'e gönderin:

```powershell
ssh root@<VPS_IP> "mkdir -p /opt/at_v2/kod /opt/at_v2/veri /opt/at_v2/raporlar /opt/at_v2/vps"
scp v2\requirements.txt root@<VPS_IP>:/opt/at_v2/
scp v2\kod\veri_altili.py v2\kod\model_altili.py v2\kod\kupon_altili.py v2\kod\misli_golge.py v2\kod\takip_altili.py v2\kod\panel_altili.py root@<VPS_IP>:/opt/at_v2/kod/
scp v2\veri\v2_arsiv.pkl.gz v2\veri\model_onbellek.pkl root@<VPS_IP>:/opt/at_v2/veri/
scp v2\vps\kur_debian.sh root@<VPS_IP>:/opt/at_v2/vps/
```

*(Telegram bildirimleri için `kod\telegram_config.json` dosyanızı da `scp kod\telegram_config.json root@<VPS_IP>:/opt/at_v2/veri/` ile kopyalayın.)*

## 2. VPS Üzerinde Kurulum (Tek Komut)
VPS terminaline bağlanıp çalıştırın (önce `8765` portunun boş olduğunu ve `ebayi.tjk.org` erişimini otomatik sınar; `TZ=Europe/Istanbul` sabitler):

```bash
chmod +x /opt/at_v2/vps/kur_debian.sh
/opt/at_v2/vps/kur_debian.sh /opt/at_v2 8765
```

*(İsteğe bağlı parola koymak isterseniz `/etc/systemd/system/at-v2-panel.service` içindeki `ExecStart` satırının sonuna `--sifre PAROLANIZ` ekleyip `systemctl daemon-reload && systemctl restart at-v2-panel` çalıştırabilirsiniz.)*

## 3. Aktif 3 Kol ve Gölge Veri Kaydı
Canlı sistem her Altılıda şu 3 kolu takip eder:
1. `rasyonel_900` (~1.125 TL)
2. `rasyonel_1800` (~2.250 TL, bağımsız açgözlü)
3. `rasyonel_1800_taban` (~2.250 TL, `rasyonel_900` atlarını taban alıp 1.800'e tamamlar)

Ayrıca her Altılı kurulumunda model puanına dokunmadan Misli sabit ihtimalli bahis oranları (FOB) ve galop verileri `veri/misli_golge.csv` dosyasına gölge olarak kaydedilir.

* **Zamanlayıcı ve panel durumu:** `systemctl status at-v2-takip.timer at-v2-panel.service`
* **Canlı günlük:** `tail -f /opt/at_v2/veri/takip_log.txt`
* **PC Tarayıcı:** `http://<VPS_IP>:8765/`
* **Tamamen kaldırmak için:**
  ```bash
  systemctl disable --now at-v2-takip.timer at-v2-panel.service
  rm -f /etc/systemd/system/at-v2-*
  systemctl daemon-reload
  rm -rf /opt/at_v2
  ```
