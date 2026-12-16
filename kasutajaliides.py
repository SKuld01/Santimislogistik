"""
Santimislogistiku tkinteri kasutajaliides.
Autorid: Sten Kuld ja Meelika Kaarna.

Programmi käivitamiseks on vaja järgnevaid teeke: geopy, requests
Programmi käivitamiseks tuleb käivitada kasutajaliides.py. Vaja läheb internetiühendust.
"""

from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import messagebox
import webbrowser
import ctypes

from santimislogistik import arvuta, vorminda_vahemaa


# --------------------------------------------------
# PROGRAMMI VÄRVID
# --------------------------------------------------

TAUST = "#3c2e2b"
PANEEL = "#4b342b"
TEKST = "#ffb959"
AKTSENT = "#626340"
VALGE = "#ffffff"


# --------------------------------------------------
# FONDI LAADIMINE TTF-FAILIST
# --------------------------------------------------

def lae_font():

    # Leiab faili asukoha
    fondi_asukoht = (
        Path(__file__).resolve().parent
        / "CaesarDressing-Regular.ttf"
    )

    # Kontrollib, kas fail on olemas
    if not fondi_asukoht.exists():
        print("Fondifaili ei leitud!")
        return

    # Laeb fondi Windowsi kaudu programmi kasutusse
    FR_PRIVATE = 0x10

    tulemus = ctypes.windll.gdi32.AddFontResourceExW(
        str(fondi_asukoht),
        FR_PRIVATE,
        0
    )

    if tulemus:
        print("Caesar Dressing font laaditud!")
    else:
        print("Fondi laadimine ebaõnnestus!")

# --------------------------------------------------
# KASUTAJALIIDESE KLASS
# --------------------------------------------------

class SantimislogistikuAken:

    def __init__(self, aken):

        # Peaaken
        self.aken = aken
        self.aken.title("Santimislogistik")
        self.aken.geometry("760x800")
        self.aken.minsize(520, 720)
        self.aken.configure(bg=TAUST)

        # Programmi tööks vajalikud muutujad
        self.sonumid = queue.Queue()
        self.tootab = False
        self.kaart_link = None

        # --------------------------------------------------
        # TAUSTAPILDI LAADIMINE
        # --------------------------------------------------

        # bg.png faili asukoht
        pildi_asukoht = (
            Path(__file__).resolve().parent / "bg.png"
        )

        # Laeb taustapildi
        self.taustapilt = tk.PhotoImage(
            file=str(pildi_asukoht)
        )

        # Loob Canvas-elemendi, mis katab kogu akna
        self.canvas = tk.Canvas(
            self.aken,
            highlightthickness=0,
            bd=0,
            bg=TAUST
        )

        self.canvas.pack(
            fill="both",
            expand=True
        )

        # --------------------------------------------------
        # TAUSTAMUSTRI KORDAMINE
        # --------------------------------------------------

        def joonista_taust(event=None):

            # Eemaldab varasemad mustrikordused
            self.canvas.delete("taust")

            # Taustapildi mõõtmed
            pildi_laius = self.taustapilt.width()
            pildi_korgus = self.taustapilt.height()

            # Canvas-elemendi mõõtmed
            akna_laius = self.canvas.winfo_width()
            akna_korgus = self.canvas.winfo_height()

            # Kordab pilti horisontaalselt ja vertikaalselt
            for x in range(0, akna_laius, pildi_laius):

                for y in range(0, akna_korgus, pildi_korgus):

                    self.canvas.create_image(
                        x,
                        y,
                        image=self.taustapilt,
                        anchor="nw",
                        tags="taust"
                    )

            # Viib mustri kõigi teiste elementide taha
            self.canvas.tag_lower("taust")

            # Kohandab elementide laiust akna suurusega
            self.paiguta_elemendid()

        # Taust joonistatakse uuesti akna suuruse muutumisel
        self.canvas.bind(
            "<Configure>",
            joonista_taust
        )

        # --------------------------------------------------
        # PEALKIRI
        # --------------------------------------------------

        # Canvas-tekst ei vaja eraldi taustavärvi
        self.pealkiri = self.canvas.create_text(
            0,
            0,
            text="SANTIMISLOGISTIK",
            font=("Caesar Dressing", 36),
            fill=TEKST,
            anchor="nw"
        )

        # Programmi kirjeldus
        self.kirjeldus = self.canvas.create_text(
            0,
            0,
            text="Leia lühim autoga läbitav ringmarsruut.",
            font=("Arial", 11),
            fill=TEKST,
            anchor="nw"
        )

        # --------------------------------------------------
        # ALGUS- JA LÕPP-AADRESS
        # --------------------------------------------------

        self.kodu_pealkiri = self.canvas.create_text(
            0,
            0,
            text="Algus- ja lõpp-aadress (kujul tänav maja nr, linn)",
            font=("Arial", 12, "bold"),
            fill=TEKST,
            anchor="nw"
        )

        # Koduaadressi sisestusväli
        self.kodu = tk.Entry(
            self.canvas,
            font=("Arial", 12),
            bg=PANEEL,
            fg=TEKST
        )

        self.kodu.insert(
            0,
            "Riia 2, Tartu"
        )

        self.kodu_aken = self.canvas.create_window(
            0,
            0,
            window=self.kodu,
            anchor="nw"
        )

        # --------------------------------------------------
        # KÜLASTATAVA AADRESSI SISESTAMINE
        # --------------------------------------------------

        self.aadress_pealkiri = self.canvas.create_text(
            0,
            0,
            text="Külastatav aadress (nt Riia 1, Tartu)",
            font=("Arial", 12, "bold"),
            fill=TEKST,
            anchor="nw"
        )

        # Aadressi sisestusväli
        self.aadress = tk.Entry(
            self.canvas,
            font=("Arial", 12),
            bg=PANEEL,
            fg=TEKST
        )

        self.aadress_aken = self.canvas.create_window(
            0,
            0,
            window=self.aadress,
            anchor="nw"
        )

        # Enter-klahv lisab aadressi nimekirja
        self.aadress.bind(
            "<Return>",
            lambda event: self.lisa_aadress()
        )

        # Aadressi lisamise nupp
        self.lisa_nupp = tk.Button(
            self.canvas,
            text="+ Lisa",
            command=self.lisa_aadress,
            bg=AKTSENT,
            fg=VALGE,
            font=("Arial", 11),
            padx=12,
            cursor="hand2"
        )

        self.lisa_aken = self.canvas.create_window(
            0,
            0,
            window=self.lisa_nupp,
            anchor="nw"
        )

        # --------------------------------------------------
        # AADRESSIDE LOENDUR
        # --------------------------------------------------

        self.loendur = self.canvas.create_text(
            0,
            0,
            text="Külastusi: 0/8",
            font=("Arial", 11),
            fill=TEKST,
            anchor="nw"
        )

        # --------------------------------------------------
        # AADRESSIDE NIMEKIRI
        # --------------------------------------------------

        self.nimekirjaraam = tk.Frame(
            self.canvas,
            bg=PANEEL
        )

        self.nimekiri = tk.Listbox(
            self.nimekirjaraam,
            height=6,
            font=("Arial", 11),
            selectmode=tk.SINGLE,
            bg=PANEEL,
            fg=TEKST
        )

        self.nimekiri.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Nimekirja kerimisriba
        kerija = tk.Scrollbar(
            self.nimekirjaraam,
            command=self.nimekiri.yview
        )

        kerija.pack(
            side="right",
            fill="y"
        )

        self.nimekiri.config(
            yscrollcommand=kerija.set
        )

        self.nimekiri_aken = self.canvas.create_window(
            0,
            0,
            window=self.nimekirjaraam,
            anchor="nw"
        )

        # --------------------------------------------------
        # AADRESSIDE HALDAMISE NUPUD
        # --------------------------------------------------

        self.eemalda_nupp = tk.Button(
            self.canvas,
            text="Eemalda valitud",
            command=self.eemalda,
            bg=AKTSENT,
            fg=VALGE,
            cursor="hand2"
        )

        self.eemalda_aken = self.canvas.create_window(
            0,
            0,
            window=self.eemalda_nupp,
            anchor="nw"
        )

        self.tyhjenda_nupp = tk.Button(
            self.canvas,
            text="Tühjenda nimekiri",
            command=self.tyhjenda,
            bg=AKTSENT,
            fg=VALGE,
            cursor="hand2"
        )

        self.tyhjenda_aken = self.canvas.create_window(
            0,
            0,
            window=self.tyhjenda_nupp,
            anchor="nw"
        )

        # --------------------------------------------------
        # MARSRUUDI ARVUTAMISE NUPP
        # --------------------------------------------------

        self.arvuta_nupp = tk.Button(
            self.canvas,
            text="ARVUTA PARIM MARSRUUT",
            command=self.alusta_arvutamist,
            bg=AKTSENT,
            fg=TEKST,
            font=("Arial", 12, "bold"),
            pady=9,
            cursor="hand2"
        )

        self.arvuta_aken = self.canvas.create_window(
            0,
            0,
            window=self.arvuta_nupp,
            anchor="nw"
        )

        # --------------------------------------------------
        # PROGRAMMI OLEKUTEATED
        # --------------------------------------------------

        self.oleku_tekst = "Valmis aadresse vastu võtma."

        self.olek = self.canvas.create_text(
            0,
            0,
            text=self.oleku_tekst,
            font=("Arial", 11),
            fill=TEKST,
            anchor="nw"
        )

        # --------------------------------------------------
        # TULEMUSTE PEALKIRI
        # --------------------------------------------------

        self.tulemus_pealkiri = self.canvas.create_text(
            0,
            0,
            text="Parim marsruut",
            font=("Arial", 14, "bold"),
            fill=TEKST,
            anchor="nw"
        )

        # --------------------------------------------------
        # MARSRUUDI TULEMUSTE KAST
        # --------------------------------------------------

        self.tulemusraam = tk.Frame(
            self.canvas,
            bg=PANEEL
        )

        self.tulemus = tk.Text(
            self.tulemusraam,
            height=10,
            wrap="word",
            bg=PANEEL,
            fg=TEKST,
            font=("Arial", 11),
            padx=12,
            pady=10,
            state="disabled"
        )

        self.tulemus.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Tulemuste kerimisriba
        tulemuskerija = tk.Scrollbar(
            self.tulemusraam,
            command=self.tulemus.yview
        )

        tulemuskerija.pack(
            side="right",
            fill="y"
        )

        self.tulemus.config(
            yscrollcommand=tulemuskerija.set
        )

        self.tulemus_aken = self.canvas.create_window(
            0,
            0,
            window=self.tulemusraam,
            anchor="nw"
        )

        # --------------------------------------------------
        # GOOGLE MAPSI NUPP
        # --------------------------------------------------

        self.kaart_nupp = tk.Button(
            self.canvas,
            text="AVA MARSRUUT GOOGLE MAPSIS",
            command=self.ava_kaart,
            state="disabled",
            bg=AKTSENT,
            fg=VALGE,
            font=("Arial", 11, "bold"),
            pady=7,
            cursor="hand2"
        )

        self.kaart_aken = self.canvas.create_window(
            0,
            0,
            window=self.kaart_nupp,
            anchor="nw"
        )

        # Kontrollib taustal tehtud arvutuste tulemusi
        self.aken.after(
            100,
            self.kontrolli_sonumeid
        )

    # --------------------------------------------------
    # ELEMENTIDE PAIGUTAMINE
    # --------------------------------------------------

    def paiguta_elemendid(self):

        # Akna mõõtmed
        laius = self.canvas.winfo_width()
        korgus = self.canvas.winfo_height()

        # Sisu maksimaalne laius
        sisu_laius = min(660, laius - 48)

        # Sisu vasak serv
        x = (laius - sisu_laius) // 2

        # Pealkiri
        self.canvas.coords(
            self.pealkiri,
            x,
            25
        )

        # Kirjeldus
        self.canvas.coords(
            self.kirjeldus,
            x,
            75
        )

        self.canvas.itemconfig(
            self.kirjeldus,
            width=sisu_laius
        )

        # Koduaadress
        self.canvas.coords(
            self.kodu_pealkiri,
            x,
            115
        )

        self.canvas.coords(
            self.kodu_aken,
            x,
            140
        )

        self.canvas.itemconfig(
            self.kodu_aken,
            width=sisu_laius,
            height=30
        )

        # Külastatav aadress
        self.canvas.coords(
            self.aadress_pealkiri,
            x,
            190
        )

        self.canvas.coords(
            self.aadress_aken,
            x,
            215
        )

        self.canvas.itemconfig(
            self.aadress_aken,
            width=sisu_laius - 100,
            height=32
        )

        # Lisa-nupp
        self.canvas.coords(
            self.lisa_aken,
            x + sisu_laius - 90,
            215
        )

        self.canvas.itemconfig(
            self.lisa_aken,
            width=90,
            height=32
        )

        # Külastuste loendur
        self.canvas.coords(
            self.loendur,
            x,
            260
        )

        # Aadresside nimekiri
        self.canvas.coords(
            self.nimekiri_aken,
            x,
            285
        )

        self.canvas.itemconfig(
            self.nimekiri_aken,
            width=sisu_laius,
            height=115
        )

        # Aadresside haldamise nupud
        self.canvas.coords(
            self.eemalda_aken,
            x,
            415
        )

        self.canvas.itemconfig(
            self.eemalda_aken,
            width=140,
            height=30
        )

        self.canvas.coords(
            self.tyhjenda_aken,
            x + 150,
            415
        )

        self.canvas.itemconfig(
            self.tyhjenda_aken,
            width=150,
            height=30
        )

        # Marsruudi arvutamise nupp
        self.canvas.coords(
            self.arvuta_aken,
            x,
            460
        )

        self.canvas.itemconfig(
            self.arvuta_aken,
            width=sisu_laius,
            height=45
        )

        # Olekuteated
        self.canvas.coords(
            self.olek,
            x,
            520
        )

        self.canvas.itemconfig(
            self.olek,
            width=sisu_laius
        )

        # Tulemuste pealkiri
        self.canvas.coords(
            self.tulemus_pealkiri,
            x,
            555
        )

        # Tulemuste kast
        self.canvas.coords(
            self.tulemus_aken,
            x,
            585
        )

        # Kohandame tulemuste kasti kõrgust
        tulemuse_korgus = max(65, korgus - 670)

        self.canvas.itemconfig(
            self.tulemus_aken,
            width=sisu_laius,
            height=tulemuse_korgus
        )

        # Google Mapsi nupp
        self.canvas.coords(
            self.kaart_aken,
            x,
            585 + tulemuse_korgus + 10
        )

        self.canvas.itemconfig(
            self.kaart_aken,
            width=sisu_laius,
            height=35
        )

    # --------------------------------------------------
    # AADRESSI LISAMINE
    # --------------------------------------------------

    def lisa_aadress(self):

        if self.tootab:
            return

        aadress = self.aadress.get().strip()

        # Kontrollime, kas aadress on sisestatud
        if not aadress:

            messagebox.showwarning(
                "Puuduv aadress",
                "Sisesta külastatav aadress."
            )
            return

        # Maksimaalselt 8 külastatavat aadressi
        if self.nimekiri.size() >= 8:

            messagebox.showwarning(
                "Piirang",
                "Lisada saab kuni 8 külastatavat aadressi."
            )
            return

        # Kontrollime korduvaid aadresse
        olemasolevad = [
            self.nimekiri.get(i).casefold()
            for i in range(self.nimekiri.size())
        ]

        if (
            aadress.casefold() in olemasolevad
            or aadress.casefold()
            == self.kodu.get().strip().casefold()
        ):

            messagebox.showwarning(
                "Korduv aadress",
                "See aadress on juba lisatud."
            )
            return

        # Lisame aadressi nimekirja
        self.nimekiri.insert(
            tk.END,
            aadress
        )

        # Tühjendame sisestusvälja
        self.aadress.delete(
            0,
            tk.END
        )

        # Uuendame loendurit
        self.canvas.itemconfig(
            self.loendur,
            text=f"Külastusi: {self.nimekiri.size()}/8"
        )

        self.aadress.focus_set()

    # --------------------------------------------------
    # VALITUD AADRESSI EEMALDAMINE
    # --------------------------------------------------

    def eemalda(self):

        valik = self.nimekiri.curselection()

        if valik and not self.tootab:

            self.nimekiri.delete(valik[0])

            self.canvas.itemconfig(
                self.loendur,
                text=f"Külastusi: {self.nimekiri.size()}/8"
            )

    # --------------------------------------------------
    # AADRESSIDE NIMEKIRJA TÜHJENDAMINE
    # --------------------------------------------------

    def tyhjenda(self):

        if not self.tootab:

            self.nimekiri.delete(
                0,
                tk.END
            )

            self.canvas.itemconfig(
                self.loendur,
                text="Külastusi: 0/8"
            )

    # --------------------------------------------------
    # TULEMUSTE KUVAMINE
    # --------------------------------------------------

    def kuva_tulemus(self, tekst):

        self.tulemus.config(state="normal")

        # Kustutab varasema tulemuse
        self.tulemus.delete(
            "1.0",
            tk.END
        )

        # Lisab uue tulemuse
        self.tulemus.insert(
            tk.END,
            tekst
        )

        self.tulemus.config(state="disabled")

    # --------------------------------------------------
    # OLEKUTEKSTI MUUTMINE
    # --------------------------------------------------

    def muuda_olekut(self, tekst):

        self.canvas.itemconfig(
            self.olek,
            text=tekst
        )

    # --------------------------------------------------
    # NUPPUDE OLEKU MUUTMINE
    # --------------------------------------------------

    def sea_tootamine(self, tootab):

        self.tootab = tootab

        olek = "disabled" if tootab else "normal"

        # Arvutamise ajal keelab muudatused
        for nupp in (
            self.lisa_nupp,
            self.eemalda_nupp,
            self.tyhjenda_nupp,
            self.arvuta_nupp
        ):

            nupp.config(state=olek)

        self.kodu.config(state=olek)
        self.aadress.config(state=olek)

        # Google Mapsi nupp aktiveerub tulemuse olemasolul
        self.kaart_nupp.config(
            state=(
                "normal"
                if self.kaart_link and not tootab
                else "disabled"
            )
        )

    # --------------------------------------------------
    # MARSRUUDI ARVUTAMISE ALUSTAMINE
    # --------------------------------------------------

    def alusta_arvutamist(self):

        kodu = self.kodu.get().strip()

        kylastused = list(
            self.nimekiri.get(0, tk.END)
        )

        # Kontrollib koduaadressi
        if not kodu:

            messagebox.showwarning(
                "Puuduv aadress",
                "Sisesta algus- ja lõpp-aadress."
            )
            return

        # Kontrollib külastatavaid aadresse
        if not kylastused:

            messagebox.showwarning(
                "Puuduvad külastused",
                "Lisa vähemalt üks külastatav aadress."
            )
            return

        # Eemaldab eelmise marsruudi
        self.kaart_link = None
        self.kuva_tulemus("")

        self.muuda_olekut(
            "Alustan arvutamist..."
        )

        self.sea_tootamine(True)

        # Käivitab arvutamise eraldi lõimes
        threading.Thread(
            target=self.arvuta_taustal,
            args=(kodu, kylastused),
            daemon=True
        ).start()

    # --------------------------------------------------
    # MARSRUUDI ARVUTAMINE TAUSTAL
    # --------------------------------------------------

    def arvuta_taustal(self, kodu, kylastused):

        try:

            # Kutsub välja olemasoleva arvutusfunktsiooni
            vastus = arvuta(
                kodu,
                kylastused,
                olek=lambda tekst: self.sonumid.put(
                    ("olek", tekst)
                )
            )

            # Saadab tulemuse kasutajaliidesele
            self.sonumid.put(
                ("valmis", vastus)
            )

        except Exception as viga:

            # Saadab veateate kasutajaliidesele
            self.sonumid.put(
                ("viga", str(viga))
            )

    # --------------------------------------------------
    # TAUSTAL TEHTUD ARVUTUSTE KONTROLLIMINE
    # --------------------------------------------------

    def kontrolli_sonumeid(self):

        try:

            while True:

                liik, sisu = self.sonumid.get_nowait()

                # Kuvab arvutamise hetkeseisu
                if liik == "olek":

                    self.muuda_olekut(sisu)

                # Marsruut on edukalt arvutatud
                elif liik == "valmis":

                    parimad, loigud, pikkus, self.kaart_link = sisu

                    read = []

                    # Koostab marsruudi aadresside nimekirja
                    for i, punkt in enumerate(parimad):

                        read.append(
                            f"{i + 1}. {punkt[0]}"
                        )

                        # Lisab järgmise punktini vahemaa
                        if i < len(loigud):

                            read.append(
                                f"    ↓ {vorminda_vahemaa(loigud[i])}"
                            )

                    # Lisab kogu marsruudi pikkuse
                    read.append(
                        f"\nKogu marsruudi pikkus: "
                        f"{vorminda_vahemaa(pikkus)}"
                    )

                    # Kuvab tulemuse
                    self.kuva_tulemus(
                        "\n".join(read)
                    )

                    self.muuda_olekut(
                        "Marsruut leitud!"
                    )

                    self.sea_tootamine(False)

                # Arvutamisel tekkis viga
                elif liik == "viga":

                    self.muuda_olekut(
                        "Arvutamine ebaõnnestus."
                    )

                    self.sea_tootamine(False)

                    messagebox.showerror(
                        "Marsruudi viga",
                        sisu
                    )

        except queue.Empty:

            # Kui uusi sõnumeid pole, jätkab hiljem
            pass

        # Kontrollib uusi sõnumeid iga 100 ms järel
        self.aken.after(
            100,
            self.kontrolli_sonumeid
        )

    # --------------------------------------------------
    # GOOGLE MAPSI AVAMINE
    # --------------------------------------------------

    def ava_kaart(self):

        if self.kaart_link:

            webbrowser.open(
                self.kaart_link
            )


# --------------------------------------------------
# PROGRAMMI KÄIVITAMINE
# --------------------------------------------------

def main():

    # Laeb fondi enne kasutajaliidese loomist
    lae_font()
    
    # Loob tkinteri peaakna
    aken = tk.Tk()

    # Loob Santimislogistiku kasutajaliidese
    SantimislogistikuAken(aken)

    # Käivitab kasutajaliidese
    aken.mainloop()


if __name__ == "__main__":
    main()