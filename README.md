# 🎙️ Whisper Summarizer Bot (GPT-5 Nano Edition)

Un bot de transcription et d'analyse intelligente qui automatise vos comptes-rendus de réunion.

## ✨ Fonctionnalités
- **Transcription locale :** Utilise OpenAI Whisper pour transcrire vos audios sans envoyer le son sur le cloud (vitesse optimisée pour Mac M1/M2/M3 via MPS).
- **Analyse intelligente :** Utilise GPT-5 Nano pour générer des résumés structurés, des points clés et des plans d'action.
- **Workflow Zero Friction :** Glissez un fichier audio dans `/input`, recevez une notification interactive et ouvrez votre compte-rendu Markdown d'un clic.
- **Suivi en direct :** Compteur de mots et barre de progression dans le terminal.

## 🚀 Installation

1. Clonez le dépôt :
```bash
git clone https://github.com/ton-pseudo/whisper-summarizer-bot.git
cd whisper-summarizer-bot
```

2. Configuration de l'environnement (Pyenv)
Le script de lancement est configuré pour utiliser un environnement spécifique nommé transcription.
```bash
pyenv virtualenv 3.10.x transcription
pyenv activate transcription
pip install openai-whisper openai python-dotenv
```

3. Configurez votre clé API dans un fichier .env :

```
OPENAI_API_KEY=votre_clé_ici
```

## 🛠️ Utilisation

Déposez vos fichiers .mp3, .m4a ou .wav dans le dossier /input. Le résultat apparaîtra dans /output.

#### Lancement rapide (Mac)

Pour lancer le bot sans passer par le terminal à chaque fois :

Permission d'exécution (à faire une seule fois) :

```
   chmod +x lancer_transcription.command
```

#### Traitement quotidien :

- Glissez vos fichiers audio (.mp3, .m4a, .wav, .mp4) dans le dossier `/input`.

- Double-cliquez sur `lancer_transcription.command`.

- Le script initialise pyenv, active l'environnement et installe Whisper si nécessaire avant de lancer `main.py`.

- Une notification macOS vous préviendra de la fin du traitement.


## 📂 Structure des fichiers

- `lancer_transcription.command` : Script Shell pour l'initialisation de l'environnement et le lancement.

- `main.py` : Logique de transcription (Whisper) et d'analyse (OpenAI).

- `/input` : Dossier source des audios (fichiers supprimés automatiquement après traitement).

- `/output` : Dossier de destination des comptes-rendus au format Markdown.

**Note** : Le script `main.py` effectue actuellement le calcul sur CPU. Pour les utilisateurs de Mac Silicon, vous pouvez modifier `device = "cpu"` par `device = "mps"` pour des performances accrues. Attention, cela peut ralentir la machine.
