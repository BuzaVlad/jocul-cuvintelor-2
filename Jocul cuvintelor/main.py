import customtkinter as ctk
import json
import random
import os
from PIL import Image

ctk.set_appearance_mode("dark")

CULOARE_FUNDAL = "#154360"
CULOARE_CASETA = "#1F618D"
CULOARE_TITLU = "#00E5FF"
CULOARE_TIMP = "#FF2A2A"
CULOARE_BANI = "#FFD700"
CULOARE_SCOR = "#00FF7F"
CULOARE_BUTON_J = "#2980B9"
CULOARE_BUTON_H = "#1A5276"
CULOARE_LITERA_BTN = "#FF8C00"
CULOARE_LITERA_HOV = "#CC7000"

BAZA_DIR = os.path.dirname(os.path.abspath(__file__))

def cale_fisier(nume):
    return os.path.join(BAZA_DIR, nume)


class JoculCuvintelorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Jocul Cuvintelor - Ediția Ta")
        self.geometry("900x700")
        self.resizable(True, True)
        self.configure(fg_color=CULOARE_FUNDAL)
        self.este_fullscreen = False
        self.geometrie_anterioara = "900x700"

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.pagini = {}
        for ClasaPagina in (MeniuPrincipal, FereastraJoc, FereastraLeaderboard, FereastraCumSeJoaca):
            nume_pagina = ClasaPagina.__name__
            pagina = ClasaPagina(parent=self.container, controller=self)
            self.pagini[nume_pagina] = pagina
            pagina.grid(row=0, column=0, sticky="nsew")

        self.bind("<Control-x>", self.reseteaza_leaderboard)
        self.bind("<Control-X>", self.reseteaza_leaderboard)
        self.bind_all("<F11>", self.comuta_fullscreen)

        self.arata_pagina("MeniuPrincipal")

    def comuta_fullscreen(self, event=None):
        self.este_fullscreen = not self.este_fullscreen
        if self.este_fullscreen:
            self.geometrie_anterioara = self.geometry()
            self.update_idletasks()
            latime = self.winfo_screenwidth()
            inaltime = self.winfo_screenheight()
            self.overrideredirect(True)
            self.geometry(f"{latime}x{inaltime}+0+0")
        else:
            self.overrideredirect(False)
            self.geometry(self.geometrie_anterioara)
            self.update_idletasks()
        self.focus_force()
        return "break"

    def arata_pagina(self, nume_pagina):
        pagina = self.pagini[nume_pagina]
        pagina.tkraise()
        self.focus_force()

        if nume_pagina == "FereastraJoc":
            pagina.start_joc()
        elif nume_pagina == "FereastraLeaderboard":
            pagina.incarca_top()

    def reseteaza_leaderboard(self, event=None):
        dialog = ctk.CTkInputDialog(text="Introduceți parola de administrator:", title="Resetare Clasament")
        parola = dialog.get_input()
        self.focus_force()

        if parola == "interact":
            with open(cale_fisier("leaderboard.json"), "w", encoding="utf-8") as f:
                json.dump([], f)
            self.pagini["FereastraLeaderboard"].incarca_top()


class MeniuPrincipal(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")

        inaltime_logo = 80

        try:
            imagine_logo = Image.open(cale_fisier("logo.png"))
            bbox_opera = imagine_logo.getbbox()
            if bbox_opera:
                imagine_logo = imagine_logo.crop(bbox_opera)
            latime_opera = max(1, int(imagine_logo.width * (inaltime_logo / max(1, imagine_logo.height))))
            logo_ctk = ctk.CTkImage(light_image=imagine_logo, dark_image=imagine_logo, size=(latime_opera, inaltime_logo))
            lbl_logo = ctk.CTkLabel(self, image=logo_ctk, text="")
            lbl_logo.place(relx=0.02, rely=0.02, anchor="nw")
        except Exception as e:
            print("Avertisment: Fișierul logo.png nu a putut fi încărcat.", e)

        try:
            imagine_logo_buzias = Image.open(cale_fisier("logo_buzias.png"))
            bbox_buzias = imagine_logo_buzias.getbbox()
            if bbox_buzias:
                imagine_logo_buzias = imagine_logo_buzias.crop(bbox_buzias)
            latime_buzias = max(1, int(imagine_logo_buzias.width * (inaltime_logo / max(1, imagine_logo_buzias.height))))
            logo_buzias_ctk = ctk.CTkImage(light_image=imagine_logo_buzias, dark_image=imagine_logo_buzias, size=(latime_buzias, inaltime_logo))
            lbl_logo_buzias = ctk.CTkLabel(self, image=logo_buzias_ctk, text="")
            lbl_logo_buzias.place(relx=0.98, rely=0.02, anchor="ne")
        except Exception as e:
            print("Avertisment: Fișierul logo_buzias.png nu a putut fi încărcat.", e)

        titlu = ctk.CTkLabel(self, text="JOCUL CUVINTELOR", font=("Arial", 50, "bold"), text_color=CULOARE_TITLU)
        titlu.pack(pady=(135, 60))

        btn_joaca = ctk.CTkButton(
            self, text="JOACĂ ACUM", font=("Arial", 22, "bold"), width=280, height=65,
            fg_color=CULOARE_BUTON_J, hover_color=CULOARE_BUTON_H,
            command=lambda: controller.arata_pagina("FereastraJoc")
        )
        btn_joaca.pack(pady=15)

        btn_cum = ctk.CTkButton(
            self, text="CUM SE JOACĂ", font=("Arial", 18, "bold"), width=280, height=55,
            fg_color="#1C2541", hover_color="#3A506B",
            command=lambda: controller.arata_pagina("FereastraCumSeJoaca")
        )
        btn_cum.pack(pady=15)

        btn_top = ctk.CTkButton(
            self, text="LEADERBOARD", font=("Arial", 18, "bold"), width=280, height=55,
            fg_color="#1C2541", hover_color="#3A506B",
            command=lambda: controller.arata_pagina("FereastraLeaderboard")
        )
        btn_top.pack(pady=15)


class FereastraCumSeJoaca(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")

        titlu = ctk.CTkLabel(self, text="REGULAMENT", font=("Arial", 40, "bold"), text_color=CULOARE_TITLU)
        titlu.pack(pady=(50, 40))

        reguli = (
            "1. Ai la dispoziție 4 minute pentru 11 cuvinte.\n\n"
            "2. Tastează direct pe ecran literele lipsă sau validează rapid cu Ctrl + G / F2.\n\n"
            "3. Comenzile rapide de pe tastatură:\n"
            "   • Space = Pornire joc de la ecranul de pauză\n"
            "   • Ctrl + G / F2 = Ghicit direct (acordă miza și trece la cuvântul următor)\n"
            "   • Ctrl + H = Ceri o literă (-100 Puncte)\n"
            "   • Ctrl + P = Pas (Sari peste cuvânt)\n"
            "   • Esc = Stop Timp (Îngheață ceasul 7s, max 2 ori/joc)\n"
            "   • Ctrl + R = Abandon / Resetare la meniu\n"
            "   • F11 = Comută Fullscreen real\n"
            "   • Enter = Verificare răspuns\n\n"
            "4. Nicio literă nu este gratuită (orice literă costă 100 puncte)."
        )

        cadru_text = ctk.CTkFrame(self, fg_color="#1C2541", corner_radius=15)
        cadru_text.pack(pady=10, padx=50, fill="both", expand=True)

        lbl_reguli = ctk.CTkLabel(cadru_text, text=reguli, font=("Arial", 22), text_color="white", justify="left")
        lbl_reguli.pack(pady=40, padx=40)

        btn_inapoi = ctk.CTkButton(
            self, text="AM ÎNȚELES", width=250, height=55, font=("Arial", 18, "bold"),
            fg_color=CULOARE_BUTON_J, hover_color=CULOARE_BUTON_H,
            command=lambda: controller.arata_pagina("MeniuPrincipal")
        )
        btn_inapoi.pack(pady=40)


class FereastraLeaderboard(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        titlu = ctk.CTkLabel(self, text="TOP 5 JUCĂTORI", font=("Arial", 40, "bold"), text_color=CULOARE_BANI)
        titlu.pack(pady=(60, 40))

        self.cadru_lista = ctk.CTkFrame(self, fg_color="#1C2541", corner_radius=15)
        self.cadru_lista.pack(pady=10, padx=100, fill="both", expand=True)

        self.lbl_clasament = ctk.CTkLabel(self.cadru_lista, text="", font=("Consolas", 28, "bold"), text_color="white", justify="left")
        self.lbl_clasament.pack(pady=40)

        btn_inapoi = ctk.CTkButton(
            self, text="ÎNAPOI LA MENIU", font=("Arial", 18, "bold"), width=250, height=55,
            fg_color="#B22222", hover_color="#8B0000",
            command=lambda: controller.arata_pagina("MeniuPrincipal")
        )
        btn_inapoi.pack(pady=40)

    def incarca_top(self):
        try:
            with open(cale_fisier("leaderboard.json"), "r", encoding="utf-8") as f:
                date = json.load(f)
        except Exception:
            date = []

        if not date:
            self.lbl_clasament.configure(text="Clasamentul a fost resetat.\nNu există scoruri înregistrate.")
            return

        text_afisaj = ""
        for i, jucator in enumerate(date[:5]):
            text_afisaj += f"{i + 1}. {str(jucator['nume']).ljust(15)} {jucator['scor']} Puncte\n\n"

        self.lbl_clasament.configure(text=text_afisaj)


class FereastraJoc(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.timer_id = None
        self.stop_timp_activ = False
        self.accepta_tastare = False
        self.joc_pornit = False
        self.eroare_activa = False
        self.cuvant_tastat = ""
        self.stop_timp_utilizari = 2
        self.stop_timp_secunde = 0
        self.runda_curenta = []
        self.cuvant_tinta = ""
        self.bani_disponibili = 0
        self.litere_afisate = []
        self.indexuri_ascunse = []
        self.timp_ramas = 240
        self.index_curent = 0
        self.scor_total = 0

        self.lbl_timp = ctk.CTkLabel(self, text="04:00", font=("Consolas", 60, "bold"), text_color=CULOARE_TIMP)
        self.lbl_timp.pack(pady=(20, 5))

        self.lbl_scor_total = ctk.CTkLabel(self, text="Scor Total: 0 Puncte", font=("Arial", 24, "bold"), text_color=CULOARE_SCOR)
        self.lbl_scor_total.pack(pady=5)

        self.cadru_definitie = ctk.CTkFrame(self, fg_color="#113550", corner_radius=10)
        self.cadru_definitie.pack(pady=25, padx=20, fill="x")

        self.lbl_definitie = ctk.CTkLabel(self.cadru_definitie, text="", font=("Arial", 26, "italic"), text_color="white", wraplength=800)
        self.lbl_definitie.pack(pady=20, padx=20)

        self.frame_cuvant = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_cuvant.pack(pady=25)

        self.lbl_bani_cuvant = ctk.CTkLabel(self, text="", font=("Arial", 24, "bold"), text_color=CULOARE_BANI)
        self.lbl_bani_cuvant.pack(pady=5)

        frame_btn = ctk.CTkFrame(self, fg_color="transparent")
        frame_btn.pack(pady=25)

        self.btn_litera = ctk.CTkButton(
            frame_btn, text="LITERĂ! (Ctrl+H)", font=("Arial", 18, "bold"), width=200, height=50,
            fg_color=CULOARE_LITERA_BTN, hover_color=CULOARE_LITERA_HOV, text_color="white", command=self.cere_litera
        )
        self.btn_litera.pack(side="left", padx=10)

        self.btn_stop = ctk.CTkButton(
            frame_btn, text="STOP TIMP (2)", font=("Arial", 18, "bold"), width=200, height=50,
            fg_color="#B22222", hover_color="#8B0000", text_color="white", command=self.activeaza_stop_timp
        )
        self.btn_stop.pack(side="left", padx=10)

        self.btn_pas = ctk.CTkButton(
            frame_btn, text="PAS (Ctrl+P)", font=("Arial", 18, "bold"), width=200, height=50,
            fg_color="#555555", hover_color="#333333", text_color="white", command=self.pas
        )
        self.btn_pas.pack(side="left", padx=10)

        btn_meniu_eroare = ctk.CTkButton(
            self, text="ÎNAPOI LA MENIU", font=("Arial", 15, "bold"), width=200, height=40,
            fg_color="#1C2541", hover_color="#3A506B",
            command=self.abandon
        )
        btn_meniu_eroare.pack(pady=(5, 10))

    def obtine_indiciu_prezentator(self, item):
        cuvant = str(item.get("cuvant", "")).strip().upper()
        definitie = str(item.get("definitie", "")).strip()
        indiciu_custom = item.get("indiciu") or item.get("explicatie")

        if indiciu_custom and str(indiciu_custom).strip():
            return str(indiciu_custom).strip()

        prima_litera = cuvant[0] if cuvant else "?"
        ultima_litera = cuvant[-1] if cuvant else "?"
        lungime = len(cuvant)
        return (
            f"Cuvânt de {lungime} litere (începe cu '{prima_litera}', se termină cu '{ultima_litera}'). "
            f"Spune simplu ideea din \"{definitie}\" fără să rostești cuvântul."
        )

    def scrie_fisier_prezentator(self):
        cale = cale_fisier("prezentator.txt")
        total = len(self.runda_curenta)
        linii = [
            "========================================",
            f"   FOAIE PREZENTATOR - {total} CUVINTE",
            "========================================",
            "Citește DEFINIȚIA; dacă participantul se blochează,",
            "folosește INDICIUL fără să spui cuvântul.",
            "========================================\n",
        ]

        for idx, item in enumerate(self.runda_curenta, start=1):
            cuvant = str(item.get("cuvant", "")).strip().upper()
            definitie = str(item.get("definitie", "")).strip()
            indiciu = self.obtine_indiciu_prezentator(item)
            linii.append(f"[{idx}/{total}] {len(cuvant)} LITERE")
            linii.append(f"  RĂSPUNS   : {cuvant}")
            linii.append(f"  DEFINIȚIE : {definitie}")
            linii.append(f"  INDICIU   : {indiciu}")
            linii.append("----------------------------------------\n")

        with open(cale, "w", encoding="utf-8") as f:
            f.write("\n".join(linii))

    def sterge_fisier_prezentator(self):
        cale = cale_fisier("prezentator.txt")
        try:
            if os.path.exists(cale):
                os.remove(cale)
        except Exception as e:
            print("Nu s-a putut șterge fișierul prezentator.txt", e)

    def incarca_baza_date(self):
        cale = cale_fisier("cuvinte.json")
        try:
            with open(cale, "r", encoding="utf-8") as f:
                baza = json.load(f)
            tipar = {"3": 1, "4": 1, "5": 2, "6": 1, "7": 2, "8": 1, "9": 1, "10": 1, "11": 1}
            runda = []
            folosite_cuvinte = set()

            for lungime, necesar in tipar.items():
                if lungime in baza and len(baza[lungime]) >= necesar:
                    disponibile = [c for c in baza[lungime] if c.get("cuvant") not in folosite_cuvinte]
                    if len(disponibile) >= necesar:
                        alese = random.sample(disponibile, necesar)
                    else:
                        alese = random.sample(baza[lungime], necesar)
                    for item in alese:
                        folosite_cuvinte.add(item.get("cuvant"))
                    runda.extend(alese)
                else:
                    print(f"Eroare cuvinte.json: lipsesc cuvinte (necesar {necesar}) pentru lungimea '{lungime}'.")
                    return None
            return runda
        except Exception as e:
            print(f"Eroare la citirea {cale}:", e)
            return None

    def start_joc(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

        self.joc_pornit = False
        self.accepta_tastare = False
        self.timp_ramas = 240
        self.index_curent = 0
        self.scor_total = 0
        self.stop_timp_activ = False
        self.eroare_activa = False
        self.cuvant_tastat = ""
        self.stop_timp_utilizari = 2
        self.stop_timp_secunde = 0

        self.lbl_timp.configure(text="04:00")
        self.actualizeaza_scor()
        self.btn_litera.configure(state="disabled")
        self.btn_pas.configure(state="disabled")
        self.btn_stop.configure(state="disabled", text="STOP TIMP (2)", fg_color="#555555")

        self.controller.unbind("<Key>")
        self.controller.bind("<Key>", self.proceseaza_tastatura)
        self.after(50, self.controller.focus_force)

        self.runda_curenta = self.incarca_baza_date()
        if not self.runda_curenta:
            for widget in self.frame_cuvant.winfo_children():
                widget.destroy()
            self.lbl_bani_cuvant.configure(text="")
            self.lbl_definitie.configure(
                text="Eroare: cuvinte.json lipsește, are sintaxă greșită sau nu are destule cuvinte. Verifică Terminalul!"
            )
            return

        try:
            self.scrie_fisier_prezentator()
        except Exception as e:
            print("Nu s-a putut genera fișierul prezentator.txt", e)

        date_cuvant = self.runda_curenta[0]
        self.cuvant_tinta = date_cuvant["cuvant"].upper()
        self.bani_disponibili = len(self.cuvant_tinta) * 100
        self.litere_afisate = ["_"] * len(self.cuvant_tinta)
        self.actualizeaza_afisaj_cuvant()

        self.lbl_definitie.configure(
            text=f"[PREGĂTIRE RUNDĂ - {len(self.runda_curenta)} CUVINTE] Prezentatorul își verifică foaia.\n👉 Apasă tasta [ SPACE ] pentru a porni jocul și cronometrul!"
        )

    def proceseaza_tastatura(self, event):
        keysym = event.keysym
        este_ctrl_apasat = (event.state & 0x0004) != 0

        if keysym == "F11":
            return

        if not self.joc_pornit:
            if keysym.lower() == "space" or event.char == " ":
                if not self.runda_curenta:
                    return "break"
                self.joc_pornit = True
                self.accepta_tastare = True
                self.btn_litera.configure(state="normal")
                self.btn_pas.configure(state="normal")
                self.btn_stop.configure(state="normal", text="STOP TIMP (2)", fg_color="#B22222", hover_color="#8B0000")
                self.incarca_cuvant_curent()
                self.actualizeaza_ceas()
                self.controller.focus_force()
                return "break"
            elif keysym.lower() == "r" and este_ctrl_apasat:
                self.abandon()
                return "break"
            return

        if keysym.lower() == "g" and este_ctrl_apasat or keysym == "F2":
            self.ghicire_rapida()
            return "break"
        if keysym.lower() == "h" and este_ctrl_apasat:
            self.cere_litera()
            return
        if keysym.lower() == "r" and este_ctrl_apasat:
            self.abandon()
            return
        if keysym.lower() == "p" and este_ctrl_apasat:
            self.pas()
            return
        if keysym.lower() == "x" and este_ctrl_apasat:
            return
        if keysym == "Escape":
            self.activeaza_stop_timp()
            return
        if keysym == "Right":
            self.pas()
            return
        if keysym == "Return":
            self.verifica_raspuns()
            return
        if keysym == "BackSpace":
            self.cuvant_tastat = self.cuvant_tastat[:-1]
            self.actualizeaza_afisaj_cuvant()
            return

        if event.char and event.char.isalpha() and not este_ctrl_apasat:
            spatii_goale = self.litere_afisate.count("_")
            if len(self.cuvant_tastat) < spatii_goale:
                self.cuvant_tastat += event.char.upper()
                self.actualizeaza_afisaj_cuvant()

    def ghicire_rapida(self):
        if not self.accepta_tastare or not self.joc_pornit:
            return
        self.scor_total += self.bani_disponibili
        self.index_curent += 1
        self.incarca_cuvant_curent()

    def incarca_cuvant_curent(self):
        if self.index_curent >= len(self.runda_curenta):
            self.final_joc(victorie=True)
            return

        if self.stop_timp_activ:
            self.stop_timp_activ = False
            stare = "normal" if self.stop_timp_utilizari > 0 else "disabled"
            culoare = "#B22222" if self.stop_timp_utilizari > 0 else "#555555"
            self.btn_stop.configure(state=stare, text=f"STOP TIMP ({self.stop_timp_utilizari})", fg_color=culoare, hover_color="#8B0000")

        date_cuvant = self.runda_curenta[self.index_curent]
        self.cuvant_tinta = date_cuvant["cuvant"].upper()

        self.bani_disponibili = len(self.cuvant_tinta) * 100
        self.litere_afisate = ["_"] * len(self.cuvant_tinta)
        self.indexuri_ascunse = list(range(len(self.cuvant_tinta)))
        self.cuvant_tastat = ""
        self.eroare_activa = False

        total_cuvinte = len(self.runda_curenta)
        self.lbl_definitie.configure(text=f"{self.index_curent + 1}/{total_cuvinte}: {date_cuvant['definitie']}")
        self.actualizeaza_afisaj_cuvant()

    def actualizeaza_afisaj_cuvant(self):
        for widget in self.frame_cuvant.winfo_children():
            widget.destroy()

        afisaj_final = []
        index_tastat = 0

        for litera in self.litere_afisate:
            if litera != "_":
                afisaj_final.append(litera)
            else:
                if index_tastat < len(self.cuvant_tastat):
                    afisaj_final.append(self.cuvant_tastat[index_tastat])
                    index_tastat += 1
                else:
                    afisaj_final.append("")

        culoare_text = CULOARE_TIMP if self.eroare_activa else CULOARE_TITLU

        for char in afisaj_final:
            lbl = ctk.CTkLabel(
                self.frame_cuvant, text=char, font=("Consolas", 45, "bold"),
                width=55, height=70, fg_color=CULOARE_CASETA, corner_radius=12, text_color=culoare_text
            )
            lbl.pack(side="left", padx=5)

        self.lbl_bani_cuvant.configure(text=f"Miza: {self.bani_disponibili} Puncte")
        self.actualizeaza_scor()

    def activeaza_stop_timp(self):
        if not self.stop_timp_activ and self.stop_timp_utilizari > 0:
            self.stop_timp_utilizari -= 1
            self.stop_timp_activ = True
            self.stop_timp_secunde = 7
            self.btn_stop.configure(text=f"GÂNDEȘTE ({self.stop_timp_secunde}s)", fg_color="#FF8C00", hover_color="#CC7000")

    def actualizeaza_scor(self):
        self.lbl_scor_total.configure(text=f"Scor Total: {self.scor_total} Puncte")

    def cere_litera(self):
        if self.indexuri_ascunse and self.bani_disponibili >= 100:
            idx = random.choice(self.indexuri_ascunse)
            self.indexuri_ascunse.remove(idx)
            self.litere_afisate[idx] = self.cuvant_tinta[idx]
            self.bani_disponibili -= 100

            self.cuvant_tastat = ""
            self.eroare_activa = False
            self.actualizeaza_afisaj_cuvant()

    def verifica_raspuns(self):
        cuvant_format = ""
        index_tastat = 0
        for litera in self.litere_afisate:
            if litera != "_":
                cuvant_format += litera
            else:
                if index_tastat < len(self.cuvant_tastat):
                    cuvant_format += self.cuvant_tastat[index_tastat]
                    index_tastat += 1
                else:
                    cuvant_format += "_"

        if cuvant_format == self.cuvant_tinta:
            self.scor_total += self.bani_disponibili
            self.index_curent += 1
            self.incarca_cuvant_curent()
        else:
            self.eroare_activa = True
            self.cuvant_tastat = ""
            self.actualizeaza_afisaj_cuvant()
            self.after(500, self.restabileste_culoare_cuvant)

    def restabileste_culoare_cuvant(self):
        self.eroare_activa = False
        if self.accepta_tastare:
            self.actualizeaza_afisaj_cuvant()

    def pas(self):
        self.index_curent += 1
        self.incarca_cuvant_curent()

    def actualizeaza_ceas(self):
        if not self.accepta_tastare or not self.joc_pornit:
            return

        if self.stop_timp_activ:
            if self.stop_timp_secunde > 0:
                self.btn_stop.configure(text=f"GÂNDEȘTE ({self.stop_timp_secunde}s)")
                self.stop_timp_secunde -= 1
            else:
                self.stop_timp_activ = False
                stare = "normal" if self.stop_timp_utilizari > 0 else "disabled"
                culoare = "#B22222" if self.stop_timp_utilizari > 0 else "#555555"
                self.btn_stop.configure(state=stare, text=f"STOP TIMP ({self.stop_timp_utilizari})", fg_color=culoare, hover_color="#8B0000")
        else:
            if self.timp_ramas > 0:
                m, s = divmod(self.timp_ramas, 60)
                self.lbl_timp.configure(text=f"{m:02d}:{s:02d}")
                self.timp_ramas -= 1
            if self.timp_ramas == 0:
                self.lbl_timp.configure(text="00:00")
                self.final_joc(victorie=False)
                return

        self.timer_id = self.after(1000, self.actualizeaza_ceas)

    def final_joc(self, victorie):
        self.accepta_tastare = False
        self.joc_pornit = False
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

        self.controller.unbind("<Key>")
        self.controller.bind("<Control-x>", self.controller.reseteaza_leaderboard)
        self.controller.bind("<Control-X>", self.controller.reseteaza_leaderboard)

        self.sterge_fisier_prezentator()

        self.lbl_timp.configure(text="00:00")
        msg = "FELICITĂRI!" if victorie else "TIMP EXPIRAT!"
        self.lbl_definitie.configure(text=f"{msg} Ai strâns {self.scor_total} Puncte.")

        self.btn_litera.configure(state="disabled")
        self.btn_pas.configure(state="disabled")
        self.btn_stop.configure(state="disabled")

        dialog = ctk.CTkInputDialog(text="Introdu numele tău pentru Leaderboard:", title="Salvare Scor")
        nume_jucator = dialog.get_input()

        if nume_jucator and nume_jucator.strip():
            self.salveaza_in_leaderboard(nume_jucator.strip(), self.scor_total)

        self.controller.arata_pagina("FereastraLeaderboard")

    def salveaza_in_leaderboard(self, nume, scor):
        fisier = cale_fisier("leaderboard.json")
        try:
            with open(fisier, "r", encoding="utf-8") as f:
                date = json.load(f)
        except Exception:
            date = []

        date.append({"nume": nume, "scor": scor})
        date = sorted(date, key=lambda x: x["scor"], reverse=True)

        with open(fisier, "w", encoding="utf-8") as f:
            json.dump(date, f, indent=4)

    def abandon(self):
        self.accepta_tastare = False
        self.joc_pornit = False
        self.controller.unbind("<Key>")
        self.controller.bind("<Control-x>", self.controller.reseteaza_leaderboard)
        self.controller.bind("<Control-X>", self.controller.reseteaza_leaderboard)
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

        self.sterge_fisier_prezentator()

        self.controller.arata_pagina("MeniuPrincipal")


if __name__ == "__main__":
    app = JoculCuvintelorApp()
    app.mainloop()
    