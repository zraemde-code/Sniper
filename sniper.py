import json, os, random, time, threading, requests
from http.server import HTTPServer, BaseHTTPRequestHandler
from bs4 import BeautifulSoup

threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), type("H", (BaseHTTPRequestHandler,), {"do_GET": lambda s: (s.send_response(200), s.end_headers(), s.wfile.write(b"OK"))})).serve_forever(), daemon=True).start()

BOT_TOKEN = "9015938284:AAGK4FGC4jRaB9L89d-Q3Z5o331OD30Dd7-Y"
CHAT_ID = "7136751374"

SUCHEN = [
    ("LOKAL", "https://www.kleinanzeigen.de/s-72160/sortierung:neueste/preis::90/delonghi-dinamica/k0l9017r30"),
    ("LOKAL", "https://www.kleinanzeigen.de/s-72160/sortierung:neueste/preis::90/siemens-eq6/k0l9017r30"),
    ("LOKAL", "https://www.kleinanzeigen.de/s-72160/sortierung:neueste/preis::75/dyson-v10/k0l9017r30"),
    ("LOKAL", "https://www.kleinanzeigen.de/s-72160/sortierung:neueste/preis::75/dyson-v11/k0l9017r30"),
    ("LOKAL", "https://www.kleinanzeigen.de/s-72160/sortierung:neueste/preis::210/ps5/k0l9017r30"),
    ("GAMING", "https://www.kleinanzeigen.de/s-konsolen/sortierung:neueste/preis::90/nintendo-switch-defekt/k0c279"),
    ("GAMING", "https://www.kleinanzeigen.de/s-konsolen/sortierung:neueste/preis::65/switch-lite-defekt/k0c279"),
    ("GAMING", "https://www.kleinanzeigen.de/s-sortierung:neueste/preis::22/joy-con-defekt/k0"),
]

IGNORIEREN = ["suche", "karton", "ovp", "tasche", "huelle", "folie", "kabel", "anleitung", "buerste", "filter"]
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0 Safari/537.36"}
DATEI = "gesehen.json"

gesehen = set(json.load(open(DATEI))) if os.path.exists(DATEI) else set()
erster_start = len(gesehen) == 0

requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": "Reselling Sniper ist online!"})
print("Bot laeuft!")

while True:
    for kategorie, url in SUCHEN:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                print(f"Status {r.status_code}")
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            for ad in soup.find_all("article", class_="aditem"):
                ad_id = ad.get("data-adid")
                if not ad_id or ad_id in gesehen or "is-topad" in ad.get("class", []):
                    continue
                titel_tag = ad.find("a", class_="ellipsis")
                if not titel_tag:
                    continue
                titel = titel_tag.text.strip()
                gesehen.add(ad_id)
                if erster_start or any(w in titel.lower() for w in IGNORIEREN):
                    continue
                preis_tag = ad.find("p", class_="aditem-main--middle--price-shipping--price")
                preis = preis_tag.text.strip() if preis_tag else "VB"
                link = "https://www.kleinanzeigen.de" + titel_tag["href"]
                text = f"[{kategorie}] <b>NEUER TREFFER!</b>\n\n<b>{titel}</b>\nPreis: {preis}\n<a href='{link}'>Anzeige oeffnen</a>"
                requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"})
                print(f"Neu: {titel}")
        except Exception as e:
            print("Fehler:", e)
        time.sleep(random.uniform(4, 7))
    json.dump(list(gesehen), open(DATEI, "w"))
    if erster_start:
        print("Erster Scan fertig!")
        erster_start = False
    time.sleep(random.uniform(50, 80))
