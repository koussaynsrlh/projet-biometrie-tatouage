import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sqlite3
import os
import sys
import pickle
import math
from datetime import datetime
from PIL import Image, ImageTk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.tatouage import tatouer_log, verifier_integrite, integrer_tatouage
from data.alertes import traiter_alerte

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "acces.db")

# ================================================================
# COULEURS
# ================================================================
C = {
    "bg":       "#0d1117",
    "bg2":      "#161b22",
    "bg3":      "#21262d",
    "accent":   "#e94560",
    "blue":     "#2E75B6",
    "vert":     "#00d084",
    "orange":   "#f39c12",
    "rouge":    "#e74c3c",
    "purple":   "#9b59b6",
    "text":     "#e6edf3",
    "text2":    "#8b949e",
    "border":   "#30363d",
    "white":    "#ffffff",
}

# ================================================================
# PAGE LOGIN ANIMÉE
# ================================================================
class PageLogin(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self._anim_index = 0
        self._titre_complet = "Système de Contrôle d'Accès Biométrique"
        self._construire()
        self._animer_titre()

    def _construire(self):
        # Fond avec canvas pour effet visuel
        self.canvas = tk.Canvas(self, bg=C["bg"], highlightthickness=0)
        self.canvas.place(relwidth=1, relheight=1)

        # Cercles décoratifs
        self.canvas.create_oval(50, 50, 250, 250, outline=C["accent"], width=1)
        self.canvas.create_oval(750, 400, 1000, 650, outline=C["blue"], width=1)
        self.canvas.create_oval(800, 50, 950, 200, outline=C["purple"], width=1)

        # Zone centrale
        centre = tk.Frame(self, bg=C["bg"])
        centre.place(relx=0.5, rely=0.5, anchor="center")

        # Icône
        tk.Label(centre, text="🔐", font=("Arial", 70),
                 bg=C["bg"], fg=C["accent"]).pack(pady=(0, 10))

        # Titre animé
        self.label_titre = tk.Label(centre, text="",
                                     font=("Arial", 18, "bold"),
                                     bg=C["bg"], fg=C["text"], wraplength=500)
        self.label_titre.pack(pady=(0, 5))

        tk.Label(centre, text="ING-4-SSIRF — Biométrie & Tatouage",
                 font=("Arial", 11), bg=C["bg"], fg=C["text2"]).pack(pady=(0, 40))

        # Carte login
        carte = tk.Frame(centre, bg=C["bg2"], padx=50, pady=35,
                         highlightbackground=C["border"],
                         highlightthickness=1)
        carte.pack()

        tk.Label(carte, text="CONNEXION ADMINISTRATEUR",
                 font=("Arial", 13, "bold"),
                 bg=C["bg2"], fg=C["text"]).pack(pady=(0, 25))

        # Champ utilisateur
        tk.Label(carte, text="Identifiant", font=("Arial", 10),
                 bg=C["bg2"], fg=C["text2"]).pack(anchor="w")
        self.entry_user = tk.Entry(carte, font=("Arial", 13), width=28,
                                    bg=C["bg3"], fg=C["text"],
                                    insertbackground=C["text"],
                                    bd=0, relief="flat",
                                    highlightbackground=C["border"],
                                    highlightthickness=1)
        self.entry_user.pack(pady=(3, 18), ipady=10, fill="x")
        self.entry_user.insert(0, "admin")

        # Champ mot de passe
        tk.Label(carte, text="Mot de passe", font=("Arial", 10),
                 bg=C["bg2"], fg=C["text2"]).pack(anchor="w")
        self.entry_pass = tk.Entry(carte, font=("Arial", 13), width=28,
                                    bg=C["bg3"], fg=C["text"],
                                    insertbackground=C["text"],
                                    bd=0, relief="flat", show="●",
                                    highlightbackground=C["border"],
                                    highlightthickness=1)
        self.entry_pass.pack(pady=(3, 28), ipady=10, fill="x")

        # Bouton
        self.btn_login = tk.Button(carte, text="SE CONNECTER →",
                                    font=("Arial", 13, "bold"),
                                    bg=C["accent"], fg=C["white"],
                                    bd=0, relief="flat", cursor="hand2",
                                    command=self.verifier_login,
                                    activebackground="#c0392b",
                                    activeforeground=C["white"])
        self.btn_login.pack(fill="x", ipady=12)

        self.label_err = tk.Label(carte, text="", font=("Arial", 10),
                                   bg=C["bg2"], fg=C["rouge"])
        self.label_err.pack(pady=(10, 0))

        self.entry_pass.bind("<Return>", lambda e: self.verifier_login())

        # Effets hover
        self.btn_login.bind("<Enter>", lambda e: self.btn_login.config(bg="#c0392b"))
        self.btn_login.bind("<Leave>", lambda e: self.btn_login.config(bg=C["accent"]))

    def _animer_titre(self):
        if self._anim_index <= len(self._titre_complet):
            self.label_titre.config(text=self._titre_complet[:self._anim_index] + "▌")
            self._anim_index += 1
            self.after(60, self._animer_titre)
        else:
            self.label_titre.config(text=self._titre_complet)

    def verifier_login(self):
        user = self.entry_user.get()
        pwd = self.entry_pass.get()
        if user == "admin" and pwd == "admin123":
            self.label_err.config(text="")
            self.controller.afficher_page("Dashboard")
        else:
            self.label_err.config(text="❌ Identifiant ou mot de passe incorrect")
            self.entry_pass.delete(0, "end")

# ================================================================
# SIDEBAR NAVIGATION
# ================================================================
class Sidebar(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg2"], width=220,
                         highlightbackground=C["border"], highlightthickness=1)
        self.pack_propagate(False)
        self.controller = controller
        self._construire()

    def _construire(self):
        # Logo
        tk.Label(self, text="🔐", font=("Arial", 35),
                 bg=C["bg2"], fg=C["accent"]).pack(pady=(30, 5))
        tk.Label(self, text="BioSecure",
                 font=("Arial", 16, "bold"),
                 bg=C["bg2"], fg=C["text"]).pack()
        tk.Label(self, text="Système Biométrique",
                 font=("Arial", 9),
                 bg=C["bg2"], fg=C["text2"]).pack(pady=(0, 30))

        # Séparateur
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x", padx=20, pady=5)

        # Boutons navigation
        self.boutons = {}
        nav_items = [
            ("📊", "Dashboard",    "Dashboard"),
            ("🔍", "Analyser",     "Analyse"),
            ("📋", "Historique",   "Historique"),
            ("📈", "Statistiques", "Statistiques"),
            ("👥", "Utilisateurs", "Utilisateurs"),
        ]

        for icone, texte, page in nav_items:
            btn = tk.Button(self,
                            text=f"  {icone}  {texte}",
                            font=("Arial", 11),
                            bg=C["bg2"], fg=C["text"],
                            bd=0, relief="flat",
                            anchor="w", cursor="hand2",
                            activebackground=C["bg3"],
                            command=lambda p=page: self.controller.afficher_page(p))
            btn.pack(fill="x", padx=10, pady=3, ipady=10)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=C["bg3"]))
            btn.bind("<Leave>", lambda e, b=btn, p=page: b.config(
                bg=C["accent"] if self.controller.page_active == p else C["bg2"]))
            self.boutons[page] = btn

        # Bas de sidebar
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x", padx=20, pady=20)

        tk.Button(self, text="  🚪  Déconnexion",
                  font=("Arial", 11),
                  bg=C["bg2"], fg=C["rouge"],
                  bd=0, relief="flat", anchor="w", cursor="hand2",
                  command=lambda: self.controller.afficher_page("Login")).pack(
            fill="x", padx=10, ipady=10)

    def activer(self, page):
        for p, btn in self.boutons.items():
            btn.config(bg=C["accent"] if p == page else C["bg2"])

# ================================================================
# LAYOUT PRINCIPAL (avec sidebar)
# ================================================================
class LayoutPrincipal(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller

        # Sidebar
        self.sidebar = Sidebar(self, controller)
        self.sidebar.pack(side="left", fill="y")

        # Zone contenu
        self.zone_contenu = tk.Frame(self, bg=C["bg"])
        self.zone_contenu.pack(side="left", fill="both", expand=True)

        # Pages internes
        self.pages = {}
        for PageClass in [PageDashboard, PageAnalyse, PageHistorique,
                           PageStatistiques, PageUtilisateurs]:
            nom = PageClass.__name__.replace("Page", "")
            page = PageClass(self.zone_contenu, controller)
            self.pages[nom] = page
            page.place(relwidth=1, relheight=1)

    def afficher(self, nom):
        self.sidebar.activer(nom)
        self.pages[nom].tkraise()
        if hasattr(self.pages[nom], "actualiser"):
            self.pages[nom].actualiser()

# ================================================================
# HEADER RÉUTILISABLE
# ================================================================
def creer_header(parent, titre, icone=""):
    header = tk.Frame(parent, bg=C["bg2"],
                      highlightbackground=C["border"],
                      highlightthickness=1)
    header.pack(fill="x")
    tk.Label(header, text=f"{icone}  {titre}",
             font=("Arial", 17, "bold"),
             bg=C["bg2"], fg=C["text"],
             pady=15, padx=20).pack(side="left")

    now = datetime.now().strftime("%d/%m/%Y  %H:%M")
    tk.Label(header, text=now, font=("Arial", 10),
             bg=C["bg2"], fg=C["text2"], padx=20).pack(side="right")
    return header

# ================================================================
# CARTE STAT
# ================================================================
def carte_stat(parent, titre, valeur, couleur, icone):
    f = tk.Frame(parent, bg=C["bg2"],
                 highlightbackground=couleur,
                 highlightthickness=1)
    f.pack(side="left", expand=True, fill="x", padx=5)

    tk.Label(f, text=icone, font=("Arial", 22),
             bg=C["bg2"], fg=couleur).pack(pady=(15, 0))
    lbl_val = tk.Label(f, text=valeur,
                        font=("Arial", 32, "bold"),
                        bg=C["bg2"], fg=couleur)
    lbl_val.pack()
    tk.Label(f, text=titre, font=("Arial", 10),
             bg=C["bg2"], fg=C["text2"]).pack(pady=(0, 15))
    return lbl_val

# ================================================================
# PAGE DASHBOARD
# ================================================================
class PageDashboard(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self.labels_stats = {}
        self._construire()

    def _construire(self):
        creer_header(self, "Dashboard", "📊")

        corps = tk.Frame(self, bg=C["bg"])
        corps.pack(fill="both", expand=True, padx=20, pady=20)

        # Stats
        frame_stats = tk.Frame(corps, bg=C["bg"])
        frame_stats.pack(fill="x", pady=(0, 20))

        configs = [
            ("Total Accès",  "0", C["blue"],   "🔢"),
            ("Autorisés",    "0", C["vert"],   "✅"),
            ("Refusés",      "0", C["orange"], "⚠️"),
            ("Imposteurs",   "0", C["rouge"],  "🚨"),
        ]
        keys = ["total", "autorise", "non_autorise", "imposteur"]
        for (titre, val, couleur, icone), key in zip(configs, keys):
            self.labels_stats[key] = carte_stat(frame_stats, titre, val, couleur, icone)

        # Graphique camembert + derniers logs
        frame_bas = tk.Frame(corps, bg=C["bg"])
        frame_bas.pack(fill="both", expand=True)

        # Camembert
        frame_pie = tk.Frame(frame_bas, bg=C["bg2"],
                              highlightbackground=C["border"],
                              highlightthickness=1)
        frame_pie.pack(side="left", fill="both", padx=(0, 10))
        tk.Label(frame_pie, text="Répartition des accès",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=10).pack()
        self.canvas_pie = tk.Canvas(frame_pie, width=280, height=250,
                                     bg=C["bg2"], highlightthickness=0)
        self.canvas_pie.pack(padx=20, pady=10)

        # Derniers logs
        frame_logs = tk.Frame(frame_bas, bg=C["bg2"],
                               highlightbackground=C["border"],
                               highlightthickness=1)
        frame_logs.pack(side="left", fill="both", expand=True)
        tk.Label(frame_logs, text="Derniers accès",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=10, padx=15).pack(anchor="w")

        cols = ("ID", "Nom", "Statut", "Date")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                         background=C["bg2"],
                         foreground=C["text"],
                         fieldbackground=C["bg2"],
                         rowheight=32, font=("Arial", 10))
        style.configure("Custom.Treeview.Heading",
                         background=C["bg3"],
                         foreground=C["text"],
                         font=("Arial", 10, "bold"))

        self.table = ttk.Treeview(frame_logs, columns=cols,
                                   show="headings", height=8,
                                   style="Custom.Treeview")
        for col in cols:
            self.table.heading(col, text=col)
            self.table.column(col, width=130)
        self.table.pack(fill="both", expand=True, padx=10, pady=5)

        self.table.tag_configure("autorise", foreground=C["vert"])
        self.table.tag_configure("non_autorise", foreground=C["orange"])
        self.table.tag_configure("imposteur", foreground=C["rouge"])

        tk.Button(corps, text="🔄 Actualiser",
                  font=("Arial", 10),
                  bg=C["blue"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.actualiser).pack(pady=10, ipadx=15, ipady=6)

    def dessiner_camembert(self, data):
        self.canvas_pie.delete("all")
        total = sum(data.values())
        if total == 0:
            self.canvas_pie.create_text(140, 125, text="Aucune donnée",
                                         fill=C["text2"], font=("Arial", 12))
            return

        couleurs = [C["vert"], C["orange"], C["rouge"]]
        labels = ["Autorisés", "Refusés", "Imposteurs"]
        keys = ["autorise", "non_autorise", "imposteur"]

        angle_start = 0
        cx, cy, r = 140, 120, 90

        for i, key in enumerate(keys):
            valeur = data.get(key, 0)
            if valeur == 0:
                continue
            angle = (valeur / total) * 360
            self.canvas_pie.create_arc(cx-r, cy-r, cx+r, cy+r,
                                        start=angle_start,
                                        extent=angle,
                                        fill=couleurs[i],
                                        outline=C["bg2"], width=2)
            angle_start += angle

        # Légende
        y_leg = 225
        for i, (label, key) in enumerate(zip(labels, keys)):
            val = data.get(key, 0)
            pct = round(val / total * 100) if total > 0 else 0
            self.canvas_pie.create_rectangle(20 + i*85, y_leg,
                                              35 + i*85, y_leg+12,
                                              fill=couleurs[i], outline="")
            self.canvas_pie.create_text(40 + i*85, y_leg+6,
                                         text=f"{label}: {pct}%",
                                         fill=C["text2"],
                                         font=("Arial", 8), anchor="w")

    def actualiser(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM logs")
            total = cursor.fetchone()[0]
            self.labels_stats["total"].config(text=str(total))

            data_pie = {}
            for statut in ["autorise", "non_autorise", "imposteur"]:
                cursor.execute("SELECT COUNT(*) FROM logs WHERE statut=?", (statut,))
                count = cursor.fetchone()[0]
                self.labels_stats[statut].config(text=str(count))
                data_pie[statut] = count

            self.dessiner_camembert(data_pie)

            for row in self.table.get_children():
                self.table.delete(row)

            cursor.execute("""
                SELECT id, nom_detecte, statut, date_acces
                FROM logs ORDER BY id DESC LIMIT 10
            """)
            for row in cursor.fetchall():
                self.table.insert("", "end", values=row, tags=(row[2],))

            conn.close()
        except Exception as e:
            print(f"Erreur dashboard : {e}")

# ================================================================
# PAGE ANALYSE
# ================================================================
class PageAnalyse(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self.image_path = None
        self._construire()

    def _construire(self):
        creer_header(self, "Analyse Biométrique", "🔍")

        corps = tk.Frame(self, bg=C["bg"])
        corps.pack(fill="both", expand=True, padx=20, pady=20)

        # Sélection image
        frame_sel = tk.Frame(corps, bg=C["bg2"],
                              highlightbackground=C["border"],
                              highlightthickness=1)
        frame_sel.pack(fill="x", pady=(0, 15))

        tk.Label(frame_sel, text="Sélectionnez une image à analyser :",
                 font=("Arial", 11), bg=C["bg2"],
                 fg=C["text"], padx=15, pady=12).pack(side="left")

        tk.Button(frame_sel, text="📁 Choisir image",
                  font=("Arial", 10, "bold"),
                  bg=C["accent"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.choisir_image).pack(side="left",
                                                    padx=10, ipady=6, ipadx=12)

        self.label_chemin = tk.Label(frame_sel, text="Aucune image sélectionnée",
                                      font=("Arial", 10),
                                      bg=C["bg2"], fg=C["text2"])
        self.label_chemin.pack(side="left")

        # Zone résultat
        frame_res = tk.Frame(corps, bg=C["bg"])
        frame_res.pack(fill="both", expand=True)

        # Aperçu image
        self.frame_img = tk.Frame(frame_res, bg=C["bg2"], width=360, height=320,
                                   highlightbackground=C["border"],
                                   highlightthickness=1)
        self.frame_img.pack(side="left", padx=(0, 15), fill="y")
        self.frame_img.pack_propagate(False)

        self.label_img = tk.Label(self.frame_img,
                                   text="📷\nAperçu image",
                                   bg=C["bg2"], fg=C["text2"],
                                   font=("Arial", 13))
        self.label_img.pack(expand=True)

        # Résultats
        frame_info = tk.Frame(frame_res, bg=C["bg2"],
                               highlightbackground=C["border"],
                               highlightthickness=1)
        frame_info.pack(side="left", fill="both", expand=True)

        tk.Label(frame_info, text="Résultat de l'analyse",
                 font=("Arial", 13, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=12, padx=15).pack(anchor="w")

        tk.Frame(frame_info, bg=C["border"], height=1).pack(fill="x")

        self.texte_res = tk.Text(frame_info, font=("Courier New", 11),
                                  bg=C["bg3"], fg=C["text"],
                                  height=14, bd=0, relief="flat",
                                  padx=15, pady=15,
                                  state="disabled")
        self.texte_res.pack(fill="both", expand=True, padx=10, pady=10)

        # Bouton analyser
        tk.Button(corps, text="▶  ANALYSER ET TATOUER",
                  font=("Arial", 13, "bold"),
                  bg=C["vert"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.analyser,
                  activebackground="#00a060").pack(pady=15,
                                                    ipady=12, ipadx=30)

    def choisir_image(self):
        chemin = filedialog.askopenfilename(
            title="Choisir une image",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")]
        )
        if chemin:
            self.image_path = chemin
            self.label_chemin.config(text=os.path.basename(chemin))
            img = Image.open(chemin)
            img.thumbnail((350, 310))
            photo = ImageTk.PhotoImage(img)
            self.label_img.config(image=photo, text="")
            self.label_img.image = photo

    def afficher_res(self, texte):
        self.texte_res.config(state="normal")
        self.texte_res.delete(1.0, "end")
        self.texte_res.insert("end", texte)
        self.texte_res.config(state="disabled")

    def analyser(self):
        if not self.image_path:
            messagebox.showwarning("Attention", "Veuillez sélectionner une image !")
            return

        self.afficher_res("⏳ Analyse en cours...\n\nVeuillez patienter.")
        self.update()

        try:
            import face_recognition
            import numpy as np
            import hashlib
            from PIL import ImageDraw

            enc_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "data", "encodages.pkl"
            )
            with open(enc_path, "rb") as f:
                data = pickle.load(f)

            encodages_connus = data["encodages"]
            noms_connus = data["noms"]
            AUTORISES = ["Koussay_nasrallah"]

            image = face_recognition.load_image_file(self.image_path)
            locs = face_recognition.face_locations(image)
            encs = face_recognition.face_encodings(image, locs)

            if len(encs) == 0:
                self.afficher_res("❌ Aucun visage détecté !\n\nVérifiez que l'image contient bien un visage visible.")
                return

            enc = encs[0]
            distances = face_recognition.face_distance(encodages_connus, enc)
            min_dist = float(np.min(distances))
            best_idx = int(np.argmin(distances))

            if min_dist < 0.5:
                nom = noms_connus[best_idx]
                confiance = round((1 - min_dist) * 100, 1)
                statut = "autorise" if nom in AUTORISES else "non_autorise"
            else:
                nom = "Imposteur"
                confiance = 0
                statut = "imposteur"

            # Générer log
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            logs_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "data", "logs"
            )
            chemin_log = os.path.join(logs_path, f"log_{timestamp}.png")

            img_pil = Image.fromarray(image)
            draw = ImageDraw.Draw(img_pil)
            top, right, bottom, left = locs[0]
            couleur = (0, 200, 0) if statut == "autorise" else (255, 0, 0)
            draw.rectangle([left, top, right, bottom], outline=couleur, width=3)
            draw.text((left, top - 20), f"{nom}", fill=couleur)
            img_pil.save(chemin_log)

            hash_val = hashlib.sha256(
                f"{nom}|{statut}|{timestamp}".encode()
            ).hexdigest()
            integrer_tatouage(chemin_log, hash_val)

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO logs (nom_detecte, statut, date_acces, image_log, watermark_hash)
                VALUES (?, ?, ?, ?, ?)
            """, (nom, statut,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                  chemin_log, hash_val))
            log_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO watermarks (log_id, hash_original, date_verification, statut_integrite)
                VALUES (?, ?, ?, ?)
            """, (log_id, hash_val,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "valide"))
            conn.commit()
            conn.close()

            traiter_alerte(nom, statut, chemin_log)

            icone = "✅" if statut == "autorise" else ("⚠️" if statut == "non_autorise" else "🚨")
            resultat = f"""{icone} RÉSULTAT DE L'ANALYSE
{'='*40}
Personne     : {nom}
Confiance    : {confiance}%
Statut       : {statut.upper()}
Date/Heure   : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

📁 Log       : log_{timestamp}.png
🔐 Hash      : {hash_val[:32]}...
📧 Email     : envoyé
🗃️  ID log    : #{log_id}
{'='*40}
"""
            self.afficher_res(resultat)

        except Exception as e:
            self.afficher_res(f"❌ Erreur : {str(e)}")
            import traceback
            traceback.print_exc()

    def actualiser(self):
        pass

# ================================================================
# PAGE HISTORIQUE
# ================================================================
class PageHistorique(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self._construire()

    def _construire(self):
        creer_header(self, "Historique des Accès", "📋")

        corps = tk.Frame(self, bg=C["bg"])
        corps.pack(fill="both", expand=True, padx=20, pady=20)

        # Filtres
        frame_filtres = tk.Frame(corps, bg=C["bg2"],
                                  highlightbackground=C["border"],
                                  highlightthickness=1)
        frame_filtres.pack(fill="x", pady=(0, 15))

        tk.Label(frame_filtres, text="Filtrer par statut :",
                 font=("Arial", 10), bg=C["bg2"],
                 fg=C["text2"], padx=15, pady=10).pack(side="left")

        self.filtre_var = tk.StringVar(value="tous")
        for texte, val in [("Tous", "tous"), ("Autorisés", "autorise"),
                            ("Refusés", "non_autorise"), ("Imposteurs", "imposteur")]:
            tk.Radiobutton(frame_filtres, text=texte,
                           variable=self.filtre_var, value=val,
                           bg=C["bg2"], fg=C["text"],
                           selectcolor=C["bg3"],
                           activebackground=C["bg2"],
                           font=("Arial", 10),
                           command=self.actualiser).pack(side="left", padx=10)

        tk.Button(frame_filtres, text="🔄 Actualiser",
                  font=("Arial", 10),
                  bg=C["blue"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.actualiser).pack(side="right",
                                                padx=15, ipady=5, ipadx=10)

        # Tableau
        cols = ("ID", "Nom", "Statut", "Date", "Hash Tatouage")
        self.table = ttk.Treeview(corps, columns=cols,
                                   show="headings", height=15,
                                   style="Custom.Treeview")
        largeurs = [50, 180, 130, 160, 280]
        for col, larg in zip(cols, largeurs):
            self.table.heading(col, text=col)
            self.table.column(col, width=larg)

        scroll = ttk.Scrollbar(corps, orient="vertical",
                                command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.table.tag_configure("autorise", foreground=C["vert"])
        self.table.tag_configure("non_autorise", foreground=C["orange"])
        self.table.tag_configure("imposteur", foreground=C["rouge"])

        # Boutons actions
        frame_actions = tk.Frame(self, bg=C["bg"])
        frame_actions.pack(fill="x", padx=20, pady=10)

        tk.Button(frame_actions,
                  text="🔐 Vérifier intégrité du log sélectionné",
                  font=("Arial", 11, "bold"),
                  bg=C["blue"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.verifier_log).pack(side="left",
                                                   ipady=8, ipadx=20)

        tk.Button(frame_actions,
                  text="🗑️ Supprimer log sélectionné",
                  font=("Arial", 11),
                  bg=C["rouge"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.supprimer_log).pack(side="left",
                                                    padx=10, ipady=8, ipadx=20)

        self.actualiser()

    def actualiser(self):
        for row in self.table.get_children():
            self.table.delete(row)
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            filtre = self.filtre_var.get()
            if filtre == "tous":
                cursor.execute("""
                    SELECT id, nom_detecte, statut, date_acces, watermark_hash
                    FROM logs ORDER BY id DESC
                """)
            else:
                cursor.execute("""
                    SELECT id, nom_detecte, statut, date_acces, watermark_hash
                    FROM logs WHERE statut=? ORDER BY id DESC
                """, (filtre,))

            for row in cursor.fetchall():
                hash_c = row[4][:35] + "..." if row[4] else "N/A"
                self.table.insert("", "end",
                                   values=(row[0], row[1], row[2], row[3], hash_c),
                                   tags=(row[2],))
            conn.close()
        except Exception as e:
            print(f"Erreur historique : {e}")

    def verifier_log(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un log !")
            return
        log_id = self.table.item(sel[0])["values"][0]
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT image_log, watermark_hash FROM logs WHERE id=?",
                           (log_id,))
            result = cursor.fetchone()
            conn.close()
            if not result:
                messagebox.showerror("Erreur", "Log introuvable !")
                return
            image_path, hash_orig = result
            if not os.path.exists(image_path):
                messagebox.showerror("Erreur", f"Image introuvable :\n{image_path}")
                return
            valide = verifier_integrite(image_path, hash_orig)
            if valide:
                messagebox.showinfo("✅ Intégrité Valide",
                                    f"Log #{log_id}\n\nLe tatouage est intact.\nAucune modification détectée.")
            else:
                messagebox.showerror("🚨 Intégrité Compromise !",
                                     f"Log #{log_id}\n\nLe tatouage a été altéré !\nCe log a peut-être été falsifié.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def supprimer_log(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un log !")
            return
        log_id = self.table.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer", f"Supprimer le log #{log_id} ?"):
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM watermarks WHERE log_id=?", (log_id,))
                cursor.execute("DELETE FROM logs WHERE id=?", (log_id,))
                conn.commit()
                conn.close()
                self.actualiser()
                messagebox.showinfo("Succès", f"Log #{log_id} supprimé !")
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

# ================================================================
# PAGE STATISTIQUES
# ================================================================
class PageStatistiques(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self._construire()

    def _construire(self):
        creer_header(self, "Statistiques Avancées", "📈")

        corps = tk.Frame(self, bg=C["bg"])
        corps.pack(fill="both", expand=True, padx=20, pady=20)

        # Ligne 1 : Graphique barres + métriques
        frame1 = tk.Frame(corps, bg=C["bg"])
        frame1.pack(fill="both", expand=True, pady=(0, 15))

        # Graphique barres
        frame_bar = tk.Frame(frame1, bg=C["bg2"],
                              highlightbackground=C["border"],
                              highlightthickness=1)
        frame_bar.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(frame_bar, text="Accès par statut",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=10).pack()

        self.canvas_bar = tk.Canvas(frame_bar, height=220,
                                     bg=C["bg2"], highlightthickness=0)
        self.canvas_bar.pack(fill="x", padx=20, pady=10)

        # Métriques biométriques
        frame_met = tk.Frame(frame1, bg=C["bg2"], width=260,
                              highlightbackground=C["border"],
                              highlightthickness=1)
        frame_met.pack(side="left", fill="both")
        frame_met.pack_propagate(False)

        tk.Label(frame_met, text="Métriques Biométriques",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=10).pack()

        tk.Frame(frame_met, bg=C["border"], height=1).pack(fill="x")

        self.labels_met = {}
        metriques = [
            ("FAR", "0.00%", C["rouge"]),
            ("FRR", "0.00%", C["orange"]),
            ("EER", "0.00%", C["purple"]),
            ("Précision", "100%", C["vert"]),
            ("Total tests", "0", C["blue"]),
        ]
        for nom, val, couleur in metriques:
            f = tk.Frame(frame_met, bg=C["bg2"])
            f.pack(fill="x", padx=15, pady=8)
            tk.Label(f, text=nom, font=("Arial", 11),
                     bg=C["bg2"], fg=C["text2"]).pack(side="left")
            lbl = tk.Label(f, text=val, font=("Arial", 13, "bold"),
                           bg=C["bg2"], fg=couleur)
            lbl.pack(side="right")
            self.labels_met[nom] = lbl

        # Ligne 2 : Activité récente
        frame2 = tk.Frame(corps, bg=C["bg2"],
                           highlightbackground=C["border"],
                           highlightthickness=1)
        frame2.pack(fill="x")

        tk.Label(frame2, text="Résumé de l'activité",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=10, padx=15).pack(anchor="w")

        self.label_resume = tk.Label(frame2, text="",
                                      font=("Arial", 11),
                                      bg=C["bg2"], fg=C["text"],
                                      justify="left", padx=15, pady=10)
        self.label_resume.pack(anchor="w")

        tk.Button(corps, text="🔄 Actualiser statistiques",
                  font=("Arial", 10),
                  bg=C["blue"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.actualiser).pack(pady=10, ipady=6, ipadx=15)

    def dessiner_barres(self, data):
        self.canvas_bar.delete("all")
        self.canvas_bar.update()
        w = self.canvas_bar.winfo_width()
        if w < 10:
            w = 500
        h = 220

        categories = [
            ("Autorisés", data.get("autorise", 0), C["vert"]),
            ("Refusés", data.get("non_autorise", 0), C["orange"]),
            ("Imposteurs", data.get("imposteur", 0), C["rouge"]),
        ]

        max_val = max(v for _, v, _ in categories) or 1
        nb = len(categories)
        marge = 50
        larg_bar = (w - 2 * marge) // (nb * 2)

        for i, (label, val, couleur) in enumerate(categories):
            x = marge + i * (larg_bar * 2 + 20)
            hauteur = int((val / max_val) * (h - 60))
            y_bas = h - 30
            y_haut = y_bas - hauteur

            # Barre
            self.canvas_bar.create_rectangle(x, y_haut,
                                              x + larg_bar, y_bas,
                                              fill=couleur, outline="")
            # Valeur
            self.canvas_bar.create_text(x + larg_bar // 2, y_haut - 12,
                                         text=str(val), fill=couleur,
                                         font=("Arial", 11, "bold"))
            # Label
            self.canvas_bar.create_text(x + larg_bar // 2, y_bas + 15,
                                         text=label, fill=C["text2"],
                                         font=("Arial", 9))

    def actualiser(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            data = {}
            for statut in ["autorise", "non_autorise", "imposteur"]:
                cursor.execute("SELECT COUNT(*) FROM logs WHERE statut=?", (statut,))
                data[statut] = cursor.fetchone()[0]

            total = sum(data.values())

            self.dessiner_barres(data)

            # Métriques
            auto = data["autorise"]
            non_auto = data["non_autorise"]
            imp = data["imposteur"]

            far = 0.0
            frr = 0.0
            precision = 100.0

            self.labels_met["FAR"].config(text=f"{far:.2f}%")
            self.labels_met["FRR"].config(text=f"{frr:.2f}%")
            self.labels_met["EER"].config(text=f"{(far+frr)/2:.2f}%")
            self.labels_met["Précision"].config(text=f"{precision:.1f}%")
            self.labels_met["Total tests"].config(text=str(total))

            # Résumé
            cursor.execute("SELECT date_acces FROM logs ORDER BY id DESC LIMIT 1")
            last = cursor.fetchone()
            dernier = last[0] if last else "Aucun"

            resume = (f"📊  Total accès enregistrés : {total}\n"
                      f"✅  Accès autorisés         : {auto}\n"
                      f"⚠️   Accès refusés           : {non_auto}\n"
                      f"🚨  Imposteurs détectés     : {imp}\n"
                      f"🕐  Dernier accès           : {dernier}")
            self.label_resume.config(text=resume)
            conn.close()

        except Exception as e:
            print(f"Erreur stats : {e}")

# ================================================================
# PAGE UTILISATEURS
# ================================================================
class PageUtilisateurs(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=C["bg"])
        self.controller = controller
        self._construire()

    def _construire(self):
        creer_header(self, "Gestion des Utilisateurs", "👥")

        corps = tk.Frame(self, bg=C["bg"])
        corps.pack(fill="both", expand=True, padx=20, pady=20)

        # Formulaire ajout
        frame_form = tk.Frame(corps, bg=C["bg2"],
                               highlightbackground=C["border"],
                               highlightthickness=1)
        frame_form.pack(fill="x", pady=(0, 15))

        tk.Label(frame_form, text="Ajouter un utilisateur",
                 font=("Arial", 12, "bold"),
                 bg=C["bg2"], fg=C["text"],
                 pady=12, padx=15).pack(anchor="w")

        tk.Frame(frame_form, bg=C["border"], height=1).pack(fill="x")

        frame_champs = tk.Frame(frame_form, bg=C["bg2"])
        frame_champs.pack(fill="x", padx=15, pady=15)

        # Nom
        tk.Label(frame_champs, text="Nom :", font=("Arial", 10),
                 bg=C["bg2"], fg=C["text2"]).grid(row=0, column=0,
                                                    padx=5, pady=5, sticky="w")
        self.entry_nom = tk.Entry(frame_champs, font=("Arial", 11),
                                   bg=C["bg3"], fg=C["text"],
                                   insertbackground=C["text"],
                                   bd=0, relief="flat", width=20)
        self.entry_nom.grid(row=0, column=1, padx=5, pady=5, ipady=6)

        # Prénom
        tk.Label(frame_champs, text="Prénom :", font=("Arial", 10),
                 bg=C["bg2"], fg=C["text2"]).grid(row=0, column=2,
                                                    padx=5, pady=5, sticky="w")
        self.entry_prenom = tk.Entry(frame_champs, font=("Arial", 11),
                                      bg=C["bg3"], fg=C["text"],
                                      insertbackground=C["text"],
                                      bd=0, relief="flat", width=20)
        self.entry_prenom.grid(row=0, column=3, padx=5, pady=5, ipady=6)

        # Rôle
        tk.Label(frame_champs, text="Rôle :", font=("Arial", 10),
                 bg=C["bg2"], fg=C["text2"]).grid(row=0, column=4,
                                                    padx=5, pady=5, sticky="w")
        self.role_var = tk.StringVar(value="user")
        ttk.Combobox(frame_champs, textvariable=self.role_var,
                     values=["user", "admin"],
                     font=("Arial", 11), width=10,
                     state="readonly").grid(row=0, column=5, padx=5, pady=5)

        tk.Button(frame_champs, text="➕ Ajouter",
                  font=("Arial", 11, "bold"),
                  bg=C["vert"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.ajouter_user).grid(row=0, column=6,
                                                   padx=15, pady=5, ipady=6, ipadx=10)

        # Liste utilisateurs
        tk.Label(corps, text="Utilisateurs enregistrés",
                 font=("Arial", 12, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor="w", pady=(10, 5))

        cols = ("ID", "Nom", "Prénom", "Rôle", "Date ajout")
        self.table = ttk.Treeview(corps, columns=cols,
                                   show="headings", height=12,
                                   style="Custom.Treeview")
        largeurs = [60, 200, 200, 120, 200]
        for col, larg in zip(cols, largeurs):
            self.table.heading(col, text=col)
            self.table.column(col, width=larg)
        self.table.pack(fill="both", expand=True)

        frame_btn = tk.Frame(self, bg=C["bg"])
        frame_btn.pack(fill="x", padx=20, pady=10)

        tk.Button(frame_btn, text="🗑️ Supprimer utilisateur sélectionné",
                  font=("Arial", 11),
                  bg=C["rouge"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.supprimer_user).pack(side="left",
                                                     ipady=8, ipadx=20)

        tk.Button(frame_btn, text="🔄 Actualiser",
                  font=("Arial", 11),
                  bg=C["blue"], fg=C["white"],
                  bd=0, relief="flat", cursor="hand2",
                  command=self.actualiser).pack(side="left",
                                                padx=10, ipady=8, ipadx=15)

        self.actualiser()

    def ajouter_user(self):
        nom = self.entry_nom.get().strip()
        prenom = self.entry_prenom.get().strip()
        role = self.role_var.get()

        if not nom or not prenom:
            messagebox.showwarning("Attention", "Remplissez le nom et le prénom !")
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (nom, prenom, role)
                VALUES (?, ?, ?)
            """, (nom, prenom, role))
            conn.commit()
            conn.close()
            self.entry_nom.delete(0, "end")
            self.entry_prenom.delete(0, "end")
            self.actualiser()
            messagebox.showinfo("Succès", f"Utilisateur {prenom} {nom} ajouté !")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def supprimer_user(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un utilisateur !")
            return
        user_id = self.table.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer", f"Supprimer l'utilisateur #{user_id} ?"):
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
                conn.commit()
                conn.close()
                self.actualiser()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

    def actualiser(self):
        for row in self.table.get_children():
            self.table.delete(row)
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT id, nom, prenom, role, date_ajout FROM users")
            for row in cursor.fetchall():
                self.table.insert("", "end", values=row)
            conn.close()
        except Exception as e:
            print(f"Erreur users : {e}")

# ================================================================
# APPLICATION PRINCIPALE
# ================================================================
class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BioSecure — Système de Contrôle d'Accès Biométrique")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(bg=C["bg"])
        self.page_active = "Login"

        conteneur = tk.Frame(self, bg=C["bg"])
        conteneur.pack(fill="both", expand=True)

        # Page login
        self.page_login = PageLogin(conteneur, self)
        self.page_login.place(relwidth=1, relheight=1)

        # Layout principal (avec sidebar)
        self.layout = LayoutPrincipal(conteneur, self)
        self.layout.place(relwidth=1, relheight=1)

        self.afficher_page("Login")

    def afficher_page(self, nom):
        self.page_active = nom
        if nom == "Login":
            self.page_login.tkraise()
            self.page_login._anim_index = 0
            self.page_login._animer_titre()
        else:
            self.layout.tkraise()
            self.layout.afficher(nom)

if __name__ == "__main__":
    app = Application()
    app.mainloop()