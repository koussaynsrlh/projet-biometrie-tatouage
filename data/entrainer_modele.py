import face_recognition
import os
import pickle
import numpy as np

def entrainer_modele():
    """
    Parcourt data/faces/ et encode tous les visages trouvés.
    Sauvegarde les encodages dans data/encodages.pkl
    """
    print("Démarrage de l'entraînement...\n")

    dossier_faces = os.path.join("data", "faces")
    encodages = []
    noms = []
    erreurs = 0

    # Parcourir chaque personne
    personnes = os.listdir(dossier_faces)
    if len(personnes) == 0:
        print("Aucune personne trouvée dans data/faces/")
        return

    for personne in personnes:
        chemin_personne = os.path.join(dossier_faces, personne)
        if not os.path.isdir(chemin_personne):
            continue

        print(f"Traitement de : {personne}")
        photos = [f for f in os.listdir(chemin_personne)
                  if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

        compteur = 0
        for photo in photos:
            chemin_photo = os.path.join(chemin_personne, photo)
            try:
                # Charger l'image
                image = face_recognition.load_image_file(chemin_photo)

                # Encoder le visage
                encs = face_recognition.face_encodings(image)

                if len(encs) > 0:
                    encodages.append(encs[0])
                    noms.append(personne)
                    compteur += 1
                else:
                    print(f"  [IGNORE] Aucun visage dans {photo}")
                    erreurs += 1

            except Exception as e:
                print(f"  [ERREUR] {photo} : {e}")
                erreurs += 1

        print(f"  {compteur} encodages réussis sur {len(photos)} photos\n")

    if len(encodages) == 0:
        print("Aucun encodage réussi ! Vérifiez vos photos.")
        return

    # Sauvegarder les encodages
    chemin_pkl = os.path.join("data", "encodages.pkl")
    with open(chemin_pkl, "wb") as f:
        pickle.dump({"encodages": encodages, "noms": noms}, f)

    print(f"Entraînement terminé !")
    print(f"  Total encodages : {len(encodages)}")
    print(f"  Personnes : {list(set(noms))}")
    print(f"  Erreurs : {erreurs}")
    print(f"  Fichier sauvegardé : {chemin_pkl}")

if __name__ == "__main__":
    entrainer_modele()