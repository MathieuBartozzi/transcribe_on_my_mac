#!/bin/bash
# Se déplacer dans le dossier du script
cd "$(dirname "$0")"

echo "--- DÉMARRAGE DU BOT (PYENV) ---"

# Initialisation de pyenv pour ce terminal
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init --path)"
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"

# Activation de ton environnement spécifique
pyenv activate transcription

# Vérification et installation de whisper si besoin
if ! python -c "import whisper" &> /dev/null; then
    echo "Installation de Whisper dans l'environnement..."
    pip install openai-whisper
fi

# Lancement du script
python main.py

read -p "Appuyez sur Entrée pour fermer..."
