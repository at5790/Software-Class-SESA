#!/bin/bash
# Runs on PythonAnywhere, called by deploy.sh over SSH.
set -eo pipefail

: "${PA_USER:?not set}"
: "${VENV:?not set}"
: "${PA_DOMAIN:?not set}"
: "${API_TOKEN:?not set; export it at the top of ~/.bashrc on PythonAnywhere}"

echo "Rebuilding $PA_DOMAIN"
git pull origin master
source "/home/$PA_USER/.virtualenvs/$VENV/bin/activate"
pip install --upgrade -r requirements.txt
pa_reload_webapp.py "$PA_DOMAIN"
echo "Done."
