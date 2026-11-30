#!/bin/bash
# Deploys to PythonAnywhere. Run by .github/workflows/main.yml.
set -eo pipefail

PA_USER='Summant'
PROJ_DIR='Software-Class-SESA'
VENV='sesa'

# the web app domain is the lowercased username
PA_DOMAIN="$(printf '%s' "$PA_USER" | tr '[:upper:]' '[:lower:]').pythonanywhere.com"

if [ -z "${DEMO_PA_PWD:-}" ]; then
    echo "DEMO_PA_PWD must be set in the env." >&2
    exit 1
fi

echo "Deploying $PA_DOMAIN from ~/$PROJ_DIR (venv: $VENV)"

sshpass -p "$DEMO_PA_PWD" ssh -o StrictHostKeyChecking=accept-new \
    "${PA_USER}@ssh.pythonanywhere.com" \
    "cd ~/$PROJ_DIR && PA_USER='$PA_USER' PROJ_DIR=\"\$HOME/$PROJ_DIR\" VENV='$VENV' PA_DOMAIN='$PA_DOMAIN' ./rebuild.sh"
