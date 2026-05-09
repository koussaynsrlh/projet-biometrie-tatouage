import face_recognition
import pickle
import numpy as np
import os

ENCODAGES_PATH = os.path.join("data", "encodages.pkl")
AUTORISES = ["Koussay_nasrallah"]
SEUIL = 0.5

with open(ENCODAGES_PATH, "rb") as f:
    data = pickle.load(f)

encodages_connus = data["encodages"]
noms_connus = data["noms"]

# Tests sur toutes les images
vrais_positifs = 0   # autorisé reconnu comme autorisé
faux_positifs = 0    # non autorisé accepté comme autorisé
vrais_negatifs = 0   # non autorisé rejeté correctement
faux_negatifs = 0    # autorisé rejeté par erreur
total_autorises = 0
total_non_autorises = 0

dossier_faces = os.path.join("data", "faces")

for personne in os.listdir(dossier_faces):
    chemin_personne = os.path.join(dossier_faces, personne)
    if not os.path.isdir(chemin_personne):
        continue

    est_autorise = personne in AUTORISES
    photos = [f for f in os.listdir(chemin_personne)
              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

    for photo in photos:
        chemin_photo = os.path.join(chemin_personne, photo)
        try:
            image = face_recognition.load_image_file(chemin_photo)
            encs = face_recognition.face_encodings(image)
            if len(encs) == 0:
                continue

            distances = face_recognition.face_distance(encodages_connus, encs[0])
            min_dist = min(distances)
            meilleur = noms_connus[np.argmin(distances)]

            accepte = (min_dist < SEUIL) and (meilleur in AUTORISES)

            if est_autorise:
                total_autorises += 1
                if accepte:
                    vrais_positifs += 1
                else:
                    faux_negatifs += 1
            else:
                total_non_autorises += 1
                if accepte:
                    faux_positifs += 1
                else:
                    vrais_negatifs += 1

        except Exception as e:
            print(f"Erreur {photo}: {e}")

FAR = (faux_positifs / total_non_autorises * 100) if total_non_autorises > 0 else 0
FRR = (faux_negatifs / total_autorises * 100) if total_autorises > 0 else 0
EER = (FAR + FRR) / 2

print("\n========== MÉTRIQUES DU SYSTÈME ==========")
print(f"Total images autorisées  : {total_autorises}")
print(f"Total images non-auth.   : {total_non_autorises}")
print(f"Vrais Positifs (VP)      : {vrais_positifs}")
print(f"Faux Positifs (FP)       : {faux_positifs}")
print(f"Vrais Négatifs (VN)      : {vrais_negatifs}")
print(f"Faux Négatifs (FN)       : {faux_negatifs}")
print(f"\nFAR (False Acceptance Rate) : {FAR:.2f}%")
print(f"FRR (False Rejection Rate)  : {FRR:.2f}%")
print(f"EER (Equal Error Rate)      : {EER:.2f}%")
print(f"Précision globale           : {((vrais_positifs+vrais_negatifs)/(total_autorises+total_non_autorises)*100):.2f}%")