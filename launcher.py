import json
import os
import subprocess
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from icoextract import IconExtractor
from PIL import Image

JSON_FILE = "igre.json"
ICONS_DIR = "icons"


class Frontend:
    def __init__(self):
        self.igre = self.ucitaj_igre()
        if not os.path.exists(ICONS_DIR):
            os.makedirs(ICONS_DIR)

    def ucitaj_igre(self):
        if os.path.exists(JSON_FILE):
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []
        return []

    def sacuvaj_igre(self):
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(self.igre, f, indent=4)

    def pokreni_igru(self, putanja):
        if os.path.exists(putanja):
            # Pokreće fajl iz njegovog radnog direktorijuma
            subprocess.Popen(putanja, cwd=os.path.dirname(putanja))

    def izvuci_ikonu(self, exe_putanja, ime_igre):
        icon_path = os.path.join(ICONS_DIR, f"{ime_igre}.ico")
        try:
            extractor = IconExtractor(exe_putanja)
            extractor.export_icon(icon_path)
            return icon_path
        except Exception:
            return None  # Ako izdvajanje ikone ne uspe

    def prikazi_igru(self, prozor, igra, index):
        ime = igra["ime"]
        putanja = igra["putanja"]
        ikona_putanja = igra.get("ikona")

        # Učitavanje ikonice ako postoji
        ctk_image = None
        if ikona_putanja and os.path.exists(ikona_putanja):
            pil_image = Image.open(ikona_putanja)
            ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(48, 48))

        # Računanje pozicije u mreži (grid layout)
        kolone = 5
        red = index // kolone
        kolona = index % kolone

        # D3D/Grid kartica za igru
        frame = ctk.CTkFrame(self.mreza_frame, width=100, height=110)
        frame.grid(row=red, column=kolona, padx=10, pady=10)

        dugme_igra = ctk.CTkButton(
            master=frame,
            text="" if ctk_image else ime[:8],
            image=ctk_image,
            width=64,
            height=64,
            command=lambda: self.pokreni_igru(putanja)
        )
        dugme_igra.pack(padx=10, pady=(10, 5))

        labela = ctk.CTkLabel(master=frame, text=ime, font=("Arial", 11, "bold"))
        labela.pack(padx=5, pady=(0, 5))

    def dodaj_igru(self, prozor):
        file_path = filedialog.askopenfilename(
            title="Izaberi izvršni fajl (.exe)",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        if file_path:
            ime_igre = os.path.splitext(os.path.basename(file_path))[0]

            # Provera da li igra već postoji
            if any(i['putanja'] == file_path for i in self.igre):
                return

            ikona_putanja = self.izvuci_ikonu(file_path, ime_igre)

            nova_igra = {
                "ime": ime_igre,
                "putanja": file_path,
                "ikona": ikona_putanja
            }

            self.igre.append(nova_igra)
            self.sacuvaj_igre()
            self.prikazi_igru(prozor, nova_igra, len(self.igre) - 1)

    def main_prozor(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        prozor = ctk.CTk()
        prozor.title("Launcher")
        prozor.geometry("780x560")

        # Gornji paneli sa komandama
        top_frame = ctk.CTkFrame(master=prozor, height=50)
        top_frame.pack(fill="x", padx=10, pady=10)

        dugme = ctk.CTkButton(
            master=top_frame,
            text="+",
            width=35,
            height=35,
            command=lambda: self.dodaj_igru(prozor)
        )
        dugme.pack(side="left", padx=10, pady=5)

        # Mreža (prikaz izabranih igara)
        self.mreza_frame = ctk.CTkScrollableFrame(master=prozor, width=740, height=470)
        self.mreza_frame.pack(padx=10, pady=(0, 10), fill="both", expand=True)

        # Učitavanje postojećih igara iz JSON-a
        for i, igra in enumerate(self.igre):
            self.prikazi_igru(prozor, igra, i)

        prozor.mainloop()


if __name__ == "__main__":
    set1 = Frontend()
    set1.main_prozor()