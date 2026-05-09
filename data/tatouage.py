from PIL import Image
import numpy as np
import hashlib
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join("database", "acces.db")

MARQUEUR_FIN = "###FIN###"

def texte_en_bits(texte):
    """Convertit un texte en liste de bits."""
    bits = []
    for char in texte:
        bits.extend([int(b) for b in format(ord(char), '08b')])
    return bits

def bits_en_texte(bits):
    """Convertit une liste de bits en texte, s'arrête au marqueur de fin."""
    texte = ""
    for i in range(0, len(bits) - 7, 8):
        octet = bits[i:i+8]
        valeur = int("".join(str(b) for b in octet), 2)
        if valeur == 0:
            break
        texte += chr(valeur)
        if texte.endswith(MARQUEUR_FIN):
            texte = texte[:-len(MARQUEUR_FIN)]
            break
    return texte

def integrer_tatouage(chemin_image, message):
    """Intègre un message dans l'image via LSB sur le canal rouge."""
    img = Image.open(chemin_image).convert("RGB")
    pixels = np.array(img, dtype=np.uint8)

    message_complet = message + MARQUEUR_FIN
    bits = texte_en_bits(message_complet)

    capacite = pixels.shape[0] * pixels.shape[1]
    if len(bits) > capacite:
        print(f"  Image trop petite ! Capacité: {capacite}, Requis: {len(bits)}")
        return False

    # Intégrer bit par bit dans le LSB du canal rouge
    flat = pixels[:, :, 0].flatten()
    for i in range(len(bits)):
        flat[i] = (flat[i] & 0b11111110) | bits[i]

    pixels[:, :, 0] = flat.reshape(pixels.shape[0], pixels.shape[1])

    img_tatouee = Image.fromarray(pixels)
    img_tatouee.save(chemin_image, format="PNG")
    print(f"  Tatouage intégré ! ({len(bits)} bits cachés dans {len(message_complet)} caractères)")
    return True

def extraire_tatouage(chemin_image, longueur_max=600):
    """Extrait le message caché depuis le LSB du canal rouge."""
    img = Image.open(chemin_image).convert("RGB")
    pixels = np.array(img, dtype=np.uint8)

    flat = pixels[:, :, 0].flatten()
    bits = [int(flat[i]) & 1 for i in range(min(longueur_max * 8, len(flat)))]

    message = bits_en_texte(bits)
    return message

def verifier_integrite(chemin_image, hash_original):
    """Compare le hash extrait avec le hash original."""
    print(f"\nVérification de : {chemin_image}")
    message_extrait = extraire_tatouage(chemin_image)
    print(f"  Hash original  : {hash_original[:40]}...")
    print(f"  Hash extrait   : {message_extrait[:40]}...")

    if message_extrait.strip() == hash_original.strip():
        print("  INTÉGRITÉ VALIDE ✓ — Le log n'a pas été modifié")
        return True
    else:
        print("  INTÉGRITÉ COMPROMISE ✗ — Le log a été altéré !")
        return False

def tatouer_log(log_id):
    """Récupère un log de la BDD et tatouage son image."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT image_log, watermark_hash FROM logs WHERE id=?", (log_id,))
    result = cursor.fetchone()
    conn.close()

    if not result:
        print(f"Log {log_id} introuvable !")
        return

    image_path, hash_val = result

    if not os.path.exists(image_path):
        print(f"Image introuvable : {image_path}")
        return

    print(f"\nTatouage du log {log_id}...")
    print(f"  Image : {image_path}")
    print(f"  Hash  : {hash_val[:40]}...")

    succes = integrer_tatouage(image_path, hash_val)

    if succes:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO watermarks 
            (log_id, hash_original, date_verification, statut_integrite)
            VALUES (?, ?, ?, ?)
        """, (log_id, hash_val,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "valide"))
        conn.commit()
        conn.close()
        print(f"  Log tatoué et enregistré dans la BDD !")
        return hash_val

if __name__ == "__main__":
    print("=== MODULE DE TATOUAGE LSB ===\n")
    print("1. Tatouer un log")
    print("2. Vérifier l'intégrité d'un log")
    choix = input("\nVotre choix (1 ou 2) : ")

    if choix == "1":
        log_id = int(input("ID du log à tatouer (1 ou 2) : "))
        hash_val = tatouer_log(log_id)
        if hash_val:
            print(f"\nConservez ce hash pour la vérification :")
            print(f"{hash_val}")

    elif choix == "2":
        chemin = input("Chemin de l'image : ")
        hash_orig = input("Hash original : ")
        verifier_integrite(chemin, hash_orig)