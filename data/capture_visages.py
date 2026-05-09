import face_recognition
import imageio.v2 as imageio
from PIL import Image, ImageDraw
import os
import time
import numpy as np

def capturer_visages(nom_personne, nb_photos=30):
    dossier = os.path.join("data", "faces", nom_personne)
    os.makedirs(dossier, exist_ok=True)

    print(f"\nCapture pour : {nom_personne}")
    print(f"Placez votre visage devant la camera...")
    print(f"Une photo sera prise toutes les 2 secondes.")
    print(f"Bougez legerement la tete entre chaque photo.\n")

    for i in range(3, 0, -1):
        print(f"  Debut dans {i} secondes...")
        time.sleep(1)

    print("\nCapture en cours...\n")

    # Ouvrir la webcam via imageio
    reader = imageio.get_reader("<video0>")

    compteur = 0
    tentatives = 0
    max_tentatives = nb_photos * 5

    while compteur < nb_photos and tentatives < max_tentatives:
        tentatives += 1

        try:
            frame = reader.get_next_data()
        except Exception:
            print("  Erreur lecture webcam, on réessaie...")
            time.sleep(1)
            continue

        # Convertir en RGB pour face_recognition
        rgb_frame = frame[:, :, :3]

        # Détecter les visages
        face_locations = face_recognition.face_locations(rgb_frame)

        if len(face_locations) > 0:
            # Prendre le premier visage détecté
            top, right, bottom, left = face_locations[0]

            # Recadrer le visage
            visage = rgb_frame[top:bottom, left:right]

            # Redimensionner en 200x200
            img = Image.fromarray(visage).convert("L")  # Niveau de gris
            img = img.resize((200, 200))

            # Sauvegarder
            chemin = os.path.join(dossier, f"{compteur+1}.jpg")
            img.save(chemin)
            compteur += 1
            print(f"  Photo {compteur}/{nb_photos} capturee !")
        else:
            print(f"  Aucun visage detecte - repositionnez-vous...")

        time.sleep(2)

    reader.close()
    print(f"\nTermine ! {compteur} photos sauvegardees dans : {dossier}")

if __name__ == "__main__":
    nom = input("Entrez votre nom (sans espaces, ex: hamdi_chebbi) : ")
    nom = nom.strip()
    capturer_visages(nom, nb_photos=30)