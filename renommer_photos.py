import os

dossier = input("Nom de la personne (ex: Koussay_nasrallah) : ")
chemin = os.path.join("data", "faces", dossier)

if not os.path.exists(chemin):
    print(f"Dossier {chemin} introuvable !")
    exit()

fichiers = [f for f in os.listdir(chemin) 
            if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
fichiers.sort()

for i, fichier in enumerate(fichiers):
    ancien = os.path.join(chemin, fichier)
    nouveau = os.path.join(chemin, f"{i+1}.jpg")
    os.rename(ancien, nouveau)
    print(f"  {fichier} → {i+1}.jpg")

print(f"\nTermine ! {len(fichiers)} photos renommees.")