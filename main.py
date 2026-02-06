import os
import time
import subprocess
from pathlib import Path
import whisper
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv() # Charge les variables du fichier .env

# === CONFIGURATION ===
INPUT_DIR = Path("./input").absolute()
OUTPUT_DIR = Path("./output").absolute()

API_KEY = os.getenv("OPENAI_API_KEY")
WHISPER_MODEL_NAME = "small"
GPT_MODEL_NAME = "gpt-5-nano"

client = OpenAI(api_key=API_KEY)

SYSTEM_PROMPT = """
Tu es un assistant expert en prise de notes, synthèse de réunions et analyse de transcriptions.

OBJECTIF
Produire une synthèse fidèle, neutre et exploitable.
- Ne jamais inventer de faits, décisions ou actions non présents dans le texte.
- En cas d'incohérence manifeste (erreur phonétique de transcription), utilise le contexte global pour rétablir le sens logique le plus probable.

RÈGLES DE RÉDACTION
- Ignorer les hésitations, répétitions et bruits conversationnels.
- Conserver la langue principale de la transcription.
- Si la transcription mentionne une date, un lieu ou des participants, les inclure dès le début du résumé.

STRUCTURE DE RÉPONSE (STRICTEMENT MARKDOWN)

1. # [Titre clair et descriptif - Max 12 mots]

2. ## Résumé
- Exactement 3 phrases synthétiques.
- Présente le contexte, les points majeurs et les conclusions.

3. ## Points clés
- Liste à puces (5 à 10 points).
- Reformulation claire et professionnelle des idées principales.

4. ## Actions à entreprendre
- Format : [Quoi] | [Qui] | [Quand] (si précisé).
- Lister uniquement les actions explicites ou clairement induites.
- Si aucune action n'est identifiable, écrire exactement : "Aucune action à entreprendre identifiée."

CONTRÔLE QUALITÉ
Vérifie que chaque point est traçable dans le texte source et qu'aucune information extérieure n'a été ajoutée.
"""

def get_ai_summary(text: str) -> str:
    try:
        response = client.responses.create(
            model=GPT_MODEL_NAME,
            instructions=SYSTEM_PROMPT,
            input=f"Transcription :\n\n{text}",
        )
        return response.output_text
    except Exception as e:
        return f"Erreur OpenAI : {e}"

def send_interactive_notification(file_path_md):
    absolute_path = file_path_md.absolute()
    applescript = f'''
    display dialog "Le résumé de {file_path_md.name} est prêt." ¬
    buttons {{"Ignorer", "Ouvrir"}} ¬
    default button "Ouvrir" ¬
    with title "Bot Transcription"
    if button returned of result is "Ouvrir" then
        do shell script "open '{absolute_path}'"
    end if
    '''
    subprocess.Popen(['osascript', '-e', applescript])

def process_files():
    INPUT_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)

    device = "cpu"
    print(f"--- 🎙️ BOT WHISPER [MODE CPU] ---")

    # Chargement du modèle avec une petite barre de chargement
    print("Chargement du modèle Whisper...")
    model = whisper.load_model(WHISPER_MODEL_NAME, device=device)
    print(f"✅ Prêt ! Surveille le dossier : {INPUT_DIR}")

    while True:
        # Scan des fichiers audio
        files = [f for f in INPUT_DIR.iterdir() if f.suffix.lower() in [".mp3", ".m4a", ".wav", ".mp4"]]

        for file_path in files:
            print(f"\n🚀 TRAITEMENT : {file_path.name}")

            try:
                # --- ÉTAPE 1 : TRANSCRIPTION LOCALE ---
                start_whisper = time.time()
                print(f"📝 Transcription en cours... [Calcul sur {device.upper()}]", end="\r")

                # On lance la transcription (verbose=False pour garder le terminal propre)
                result = model.transcribe(str(file_path), language="fr", fp16=False, verbose=False)

                raw_text = result["text"].strip()
                word_count = len(raw_text.split())
                dur_w = time.time() - start_whisper

                # On efface la ligne d'attente et on affiche le bilan transcription
                print(f"✅ Transcription terminée : {word_count} mots en {dur_w:.1f}s".ljust(50))

                # --- ÉTAPE 2 : ANALYSE IA ---
                print(f"🧠 Analyse par {GPT_MODEL_NAME}...", end="\r")
                start_ai = time.time()
                summary = get_ai_summary(raw_text)
                dur_ai = time.time() - start_ai
                print(f"✅ Analyse terminée en {dur_ai:.1f}s".ljust(50))

                # --- ÉTAPE 3 : SAUVEGARDE MARKDOWN ---
                output_file = OUTPUT_DIR / f"{file_path.stem}.md"
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(f"# {file_path.stem}\n\n")
                    f.write(f"> 📊 **Statistiques de traitement**\n")
                    f.write(f"> - **Mots transcrits :** {word_count}\n")
                    f.write(f"> - **Temps Whisper :** {dur_w:.1f}s\n")
                    f.write(f"> - **Temps Analyse IA :** {dur_ai:.1f}s\n\n")
                    f.write(summary)


                # --- ÉTAPE 4 : NETTOYAGE ---
                os.remove(file_path)
                print(f"✨ Fichier audio supprimé. Résumé prêt dans /output.")

                # --- ÉTAPE 5 : NOTIFICATION INTERACTIVE ---
                # On utilise AppleScript pour créer une fenêtre avec un bouton "Ouvrir"
                script_alerte = f'''
                osascript -e 'display dialog "Résumé de \\"{file_path.stem}\\" prêt ({word_count} mots)" buttons {{"Ouvrir", "OK"}} default button "Ouvrir" with title "✅ Transcription Finie"' \
                -e 'if button returned of result is "Ouvrir" then do shell script "open \\"{output_file.absolute()}\\""' &
                '''
                os.system(script_alerte)

            except Exception as e:
                print(f"\n❌ Erreur lors du traitement de {file_path.name} :")
                print(f"   {str(e)}")

        # Pause de 5 secondes avant le prochain scan pour ne pas surcharger le processeur
        time.sleep(5)

if __name__ == "__main__":
    try:
        process_files()
    except KeyboardInterrupt:
        print("\nArrêt.")
