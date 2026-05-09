import smtplib
import ssl
import os
import sqlite3
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime

# ================================================================
# CONFIGURATION EMAIL — modifiez ces valeurs
# ================================================================
EMAIL_EXPEDITEUR = "kousay.nasrallah@edu.isetcom.tn"     # Votre Gmail
EMAIL_MOT_PASSE  = "tucbxkosfgenfuhf"   # Mot de passe d'application Gmail
EMAIL_DESTINATAIRE = "kousay.nasrallah@edu.isetcom.tn"  # Email qui reçoit les alertes

DB_PATH = os.path.join("database", "acces.db")

# ================================================================
# FONCTIONS D'ALERTE
# ================================================================

def envoyer_email(sujet, corps_html, image_path=None):
    """Envoie un email avec optionnellement une image en pièce jointe."""
    try:
        msg = MIMEMultipart("related")
        msg["Subject"] = sujet
        msg["From"] = EMAIL_EXPEDITEUR
        msg["To"] = EMAIL_DESTINATAIRE

        # Corps HTML
        msg.attach(MIMEText(corps_html, "html"))

        # Pièce jointe image
        if image_path and os.path.exists(image_path):
            with open(image_path, "rb") as f:
                img = MIMEImage(f.read())
                img.add_header("Content-Disposition", "attachment",
                               filename=os.path.basename(image_path))
                msg.attach(img)

        # Connexion SMTP Gmail
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(EMAIL_EXPEDITEUR, EMAIL_MOT_PASSE)
            server.sendmail(EMAIL_EXPEDITEUR, EMAIL_DESTINATAIRE, msg.as_string())

        print(f"  Email envoyé à {EMAIL_DESTINATAIRE} !")
        return True

    except Exception as e:
        print(f"  Erreur email : {e}")
        return False

def alerte_acces_autorise(nom, image_path=None):
    """Envoie une notification d'accès autorisé."""
    now = datetime.now().strftime("%d/%m/%Y à %H:%M:%S")
    sujet = f"✅ Accès autorisé — {nom}"
    corps = f"""
    <html><body>
    <h2 style='color:green;'>✅ Accès Autorisé</h2>
    <p><b>Personne :</b> {nom}</p>
    <p><b>Date/Heure :</b> {now}</p>
    <p><b>Statut :</b> Accès accordé</p>
    <hr>
    <p style='color:gray;font-size:12px;'>Système de contrôle d'accès biométrique</p>
    </body></html>
    """
    envoyer_email(sujet, corps, image_path)

def alerte_acces_refuse(nom, image_path=None):
    """Envoie une alerte d'accès refusé."""
    now = datetime.now().strftime("%d/%m/%Y à %H:%M:%S")
    sujet = f"⚠️ Accès refusé — {nom}"
    corps = f"""
    <html><body>
    <h2 style='color:orange;'>⚠️ Accès Refusé</h2>
    <p><b>Personne connue :</b> {nom}</p>
    <p><b>Date/Heure :</b> {now}</p>
    <p><b>Statut :</b> Personne connue mais non autorisée</p>
    <p>Cette personne est enregistrée dans le système mais n'a pas les droits d'accès.</p>
    <hr>
    <p style='color:gray;font-size:12px;'>Système de contrôle d'accès biométrique</p>
    </body></html>
    """
    envoyer_email(sujet, corps, image_path)

def alerte_imposteur(image_path=None):
    """Envoie une alarme pour un imposteur détecté."""
    now = datetime.now().strftime("%d/%m/%Y à %H:%M:%S")
    sujet = "🚨 ALARME — Imposteur détecté !"
    corps = f"""
    <html><body>
    <h2 style='color:red;'>🚨 ALARME — Imposteur Détecté !</h2>
    <p><b>Date/Heure :</b> {now}</p>
    <p><b>Statut :</b> Visage inconnu du système</p>
    <p style='color:red;'><b>Action requise : Vérifiez immédiatement la zone sécurisée !</b></p>
    <p>Une capture de l'imposteur est jointe à cet email.</p>
    <hr>
    <p style='color:gray;font-size:12px;'>Système de contrôle d'accès biométrique</p>
    </body></html>
    """
    envoyer_email(sujet, corps, image_path)

def traiter_alerte(nom_detecte, statut, image_path=None):
    """
    Fonction principale — envoie la bonne alerte selon le statut.
    autorise / non_autorise / imposteur
    """
    print(f"\nTraitement alerte : {statut} pour {nom_detecte}")

    if statut == "autorise":
        alerte_acces_autorise(nom_detecte, image_path)
    elif statut == "non_autorise":
        alerte_acces_refuse(nom_detecte, image_path)
    elif statut == "imposteur":
        alerte_imposteur(image_path)
    else:
        print(f"  Statut inconnu : {statut}")

if __name__ == "__main__":
    print("=== TEST DES ALERTES EMAIL ===\n")
    print("1. Tester alerte accès autorisé")
    print("2. Tester alerte accès refusé")
    print("3. Tester alarme imposteur")
    choix = input("\nVotre choix : ")

    if choix == "1":
        alerte_acces_autorise("Koussay_nasrallah")
    elif choix == "2":
        alerte_acces_refuse("inconnu")
    elif choix == "3":
        alerte_imposteur()