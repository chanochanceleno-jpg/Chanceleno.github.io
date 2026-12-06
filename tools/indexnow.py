"""Prévient les moteurs IndexNow (Bing, et par lui Copilot ; Yandex, Seznam, Naver…) après chaque publication.

Lancé par GitHub Actions une fois le site publié (.github/workflows/deploy.yml). Lit le sitemap EN LIGNE
(https://chanceleno.com/sitemap.xml) et envoie toutes ses adresses à api.indexnow.org.
La clé est publique par nature : elle doit être lisible à https://chanceleno.com/<clé>.txt (fichier dans static/).
Un échec n'empêche jamais la publication : le script affiche un avertissement et s'arrête sans erreur.
Bibliothèque standard uniquement.
"""

import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

HOST = "chanceleno.com"
KEY = "3ce5fa8459f125fa2903d3c7fd31be34"
SITEMAP = "https://%s/sitemap.xml" % HOST
ENDPOINT = "https://api.indexnow.org/indexnow"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "chanceleno-indexnow"})
    with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310 (adresses fixes en https)
        return r.read()


def main():
    # GitHub Pages met parfois une minute à servir la nouvelle version : on vérifie d'abord la clé en ligne.
    for essai in range(6):
        try:
            if get("https://%s/%s.txt" % (HOST, KEY)).decode().strip() == KEY:
                break
        except Exception:  # noqa: BLE001
            pass
        time.sleep(20)
    else:
        print("::warning::Clé IndexNow introuvable en ligne : envoi annulé.")
        return

    try:
        urls = [loc.text.strip() for loc in ET.fromstring(get(SITEMAP)).findall("s:url/s:loc", NS) if loc.text]
    except Exception as e:  # noqa: BLE001
        print("::warning::Sitemap illisible (%s) : envoi IndexNow annulé." % e)
        return
    if not urls:
        print("::warning::Sitemap vide : rien à envoyer.")
        return

    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": "https://%s/%s.txt" % (HOST, KEY),
                       "urlList": urls[:10000]}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:  # nosec B310
            print("IndexNow : %d adresses envoyées (réponse %d)." % (len(urls), r.status))
    except Exception as e:  # noqa: BLE001
        print("::warning::IndexNow a refusé l'envoi (%s)." % e)


if __name__ == "__main__":
    sys.exit(main())
