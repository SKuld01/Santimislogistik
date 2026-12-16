"""
Santimislogistik.
Autorid: Sten Kuld ja Meelika Kaarna.

Programmi käivitamiseks on vaja järgnevaid teeke: geopy, requests, (itertools, time peaksid püütoniga kaasas olema)
Programmi käivitamiseks tuleb käivitada kasutajaliides.py. Vaja läheb internetiühendust.
Programmi töö võib natuke aega võtta päringute ning arvutuste tegemiseks.
"""

import itertools
import time

import requests
from geopy.geocoders import Nominatim
from geopy.exc import GeopyError

geolokaator = Nominatim(user_agent="santimislogistik")


class MarsruudiViga(Exception):
    """Kasutajale arusaadavalt kuvatav marsruudi arvutamise viga."""


def koordinaatide_leidja(aadressid, olek=None):
    """Leiab kõigi aadresside koordinaadid; vigaseid aadresse ei jäeta vahele."""
    koordinaadid = []
    for i, aadress in enumerate(aadressid):
        if olek:
            olek(f"Kontrollin aadressi {i + 1}/{len(aadressid)}: {aadress}")
        try:
            asukoht = geolokaator.geocode(aadress, timeout=15)
        except (GeopyError, requests.RequestException, OSError) as viga:
            raise MarsruudiViga(f"Aadressiteenusega ühendamine ebaõnnestus: {viga}") from viga
        if asukoht is None:
            raise MarsruudiViga(f"Aadressi ei leitud: {aadress}\nKontrolli kirjapilti ja linna.")
        koordinaadid.append((aadress, asukoht.longitude, asukoht.latitude))
        # Avalik Nominatim lubab maksimaalselt ühe päringu sekundis, seega vajalik viivitus.
        if i < len(aadressid) - 1:
            time.sleep(1.1)
    return koordinaadid


def asukohtade_vahemaad(koordinaadid):
    """Küsib OSRM-ilt sõiduteede vahemaade maatriksi meetrites."""
    punktid = ";".join(f"{p[1]},{p[2]}" for p in koordinaadid)
    url = f"https://router.project-osrm.org/table/v1/driving/{punktid}"
    try: #Kontroll, kas OSRM saadab õiged andmed või kas üldse vastab
        vastus = requests.get(url, params={"annotations": "distance"}, timeout=30)
        vastus.raise_for_status()
        andmed = vastus.json()
    except (requests.RequestException, ValueError) as viga:
        raise MarsruudiViga(f"OSRM-i teenusega tekkis probleem: {viga}") from viga
    if andmed.get("code") != "Ok" or not andmed.get("distances"):
        raise MarsruudiViga("OSRM ei tagastanud korrektseid vahemaid.")
    vahemaad = andmed["distances"]
    n = len(koordinaadid)
    if len(vahemaad) != n or any(len(rida) != n for rida in vahemaad): #Kontroll, kas kõik aadressid said koordinaadid ning kas omavahel läbitavalt ühenduses
        raise MarsruudiViga("Vahemaade maatriksi suurus ei vasta aadresside arvule.")
    if any(vahemaa is None for rida in vahemaad for vahemaa in rida):
        raise MarsruudiViga("Mõne aadressipaari vahel puudub autoga läbitav teekond.")
    return vahemaad


def marsruudi_arvutaja(koordinaadid, vahemaad):
    """Leiab lühima ringmarsruudi: algus ja lõpp on esimene aadress."""
    if len(koordinaadid) < 2:
        return koordinaadid, 0
    parim_marsruut = None
    vähim_vahemaa = float("inf")
    for permutatsioon in itertools.permutations(range(1, len(koordinaadid))):
        marsruut = (0,) + permutatsioon + (0,)
        pikkus = 0
        for i in range(len(marsruut) - 1):
            algus = marsruut[i]
            lopp = marsruut[i + 1]
            pikkus += vahemaad[algus][lopp]
        if pikkus < vähim_vahemaa:
            vähim_vahemaa = pikkus
            parim_marsruut = marsruut
    return [koordinaadid[i] for i in parim_marsruut], vähim_vahemaa


def google_maps_link(parimad_koordinaadid):
    """Koostab Google Mapsi suunalingi marsruudi järjekorras."""
    punktid = [f"{p[2]},{p[1]}" for p in parimad_koordinaadid]
    return "https://www.google.com/maps/dir/" + "/".join(punktid)


def vorminda_vahemaa(meetrid):
    """Kuvab lühikese vahemaa meetrites ja pikema kilomeetrites."""
    if meetrid >= 1000:
        return f"{meetrid / 1000:.1f} km"
    return f"{round(meetrid / 50) * 50:.0f} m"


def arvuta(kodu_aadress, kylastused, olek=None):
    """Kogu arvutus ühes funktsioonis, mida kasutajaliides saab kutsuda."""
    kodu_aadress = kodu_aadress.strip()
    kylastused = [a.strip() for a in kylastused]
    if not kodu_aadress:
        raise MarsruudiViga("Sisesta alustamise ja lõpetamise aadress.")
    if not 1 <= len(kylastused) <= 8:
        raise MarsruudiViga("Lisa 1 kuni 8 külastatavat aadressi.")
    if any(not a for a in kylastused):
        raise MarsruudiViga("Aadress ei tohi olla tühi.")
    if len({a.casefold() for a in [kodu_aadress] + kylastused}) != len(kylastused) + 1:
        raise MarsruudiViga("Sama aadress on sisestatud mitu korda.")
    koordinaadid = koordinaatide_leidja([kodu_aadress] + kylastused, olek)
    if olek:
        olek("Küsin sõiduteede vahemaid...")
    vahemaad = asukohtade_vahemaad(koordinaadid)
    if olek:
        olek("Otsin lühimat marsruuti...")
    parimad, pikkus = marsruudi_arvutaja(koordinaadid, vahemaad)
    jarjestus = [koordinaadid.index(p) for p in parimad]
    loigud = [vahemaad[jarjestus[i]][jarjestus[i + 1]]
              for i in range(len(jarjestus) - 1)]
    return parimad, loigud, pikkus, google_maps_link(parimad)


if __name__ == "__main__":
    print("Käivita graafiline kasutajaliides failist kasutajaliides.py.")
