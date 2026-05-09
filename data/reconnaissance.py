import face_recognition
import pickle
import os
import sqlite3
from datetime import datetime
from PIL import Image, ImageDraw
import hashlib

# Chemins
DB_PATH = os.path.join("database", "acces.db")
ENCODAGES_PATH = os.path.join("data", "encodages.pkl")
LOGS_PATH = os.path.join("data", "logs")

# Utilisateurs autorisés — mettez votre nom exact ici
UTILISATEURS_AUTORISES = ["Koussay_nasrallah"]

def charger_encodages():
    with open(ENCODAGES_PATH, "rb") as f:
        data = pickle.load(f)
    return data["encodages"], data["noms"]

def sauvegarder_log(nom_detecte, statut, image_path, watermark_hash):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO logs (nom_detecte, statut, date_acces, image_log, watermark_hash)
        VALUES (?, ?, ?, ?, ?)
    """, (nom_detecte, statut, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
          image_path, watermark_hash))
    conn.commit()
    log_id = cursor.lastrowid
    conn.close()
    return log_id

def generer_hash(texte):
    return hashlib.sha256(texte.encode()).hexdigest()

def reconnaitre_visage(chemin_image):
    """
    Reconnaît le visage dans une image et enregistre le log.
    """
    print(f"\nAnalyse de : {chemin_image}")

    # Charger les encodages
    encodages_connus, noms_connus = charger_encodages()

    # Charger l'image à analyser
    image = face_recognition.load_image_file(chemin_image)
    face_locations = face_recognition.face_locations(image)
    face_encodings = face_recognition.face_encodings(image, face_locations)

    if len(face_encodings) == 0:
        print("Aucun visage détecté dans l'image !")
        return

    print(f"{len(face_encodings)} visage(s) détecté(s)")

    for i, (face_encoding, face_location) in enumerate(zip(face_encodings, face_locations)):
        # Comparer avec les encodages connus
        distances = face_recognition.face_distance(encodages_connus, face_encoding)
        min_distance = min(distances)
        meilleur_index = distances.argmin()

        seuil = 0.5  # Plus le seuil est bas, plus c'est strict

        if min_distance < seuil:
            nom = noms_connus[meilleur_index]
            confiance = round((1 - min_distance) * 100, 1)

            if nom in UTILISATEURS_AUTORISES:
                statut = "autorise"
                print(f"  Visage {i+1} : {nom} ({confiance}%) — ACCÈS AUTORISÉ ✓")
            else:
                statut = "non_autorise"
                print(f"  Visage {i+1} : {nom} ({confiance}%) — ACCÈS REFUSÉ ✗")
        else:
            nom = "Imposteur"
            statut = "imposteur"
            confiance = 0
            print(f"  Visage {i+1} : IMPOSTEUR DÉTECTÉ — ALARME !")

        # Générer image log avec annotation
        img_pil = Image.fromarray(image)
        draw = ImageDraw.Draw(img_pil)
        top, right, bottom, left = face_location
        couleur = (0, 255, 0) if statut == "autorise" else (255, 0, 0)
        draw.rectangle([left, top, right, bottom], outline=couleur, width=3)
        draw.text((left, top - 20), f"{nom} ({statut})", fill=couleur)

        # Sauvegarder l'image log
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nom_log = f"log_{timestamp}_{i+1}.png"
        chemin_log = os.path.join(LOGS_PATH, nom_log)
        img_pil.save(chemin_log)

        # Générer hash pour tatouage
        contenu_hash = f"{nom}|{statut}|{timestamp}"
        hash_val = generer_hash(contenu_hash)

        # Sauvegarder dans la BDD
        log_id = sauvegarder_log(nom, statut, chemin_log, hash_val)
        print(f"  Log sauvegardé : {chemin_log}")
        print(f"  Hash : {hash_val[:20]}...")
        print(f"  ID log : {log_id}")

if __name__ == "__main__":
    chemin = input("Chemin vers l'image à analyser (ex: data/faces/Koussay_nasrallah/1.jpg) : ")
    reconnaitre_visage(chemin)