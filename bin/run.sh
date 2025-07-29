#! /bin/bash

# Carica .env
set -a
source /home/crociere/crew/.env
set +a

#funzione che chiude eventuale processo già creato
term_handler() {
    kill -TERM "$child_pid"
    wait "$child_pid"
}
#esegue funzione
trap 'term_handler' SIGTERM

source /venv/bin/activate
cd /home/crociere/crew

# export ENVIRONMENT=local
echo "environment : $ENVIRONMENT"

if [[ "$ENVIRONMENT" == "local" ]]; then
    RELOAD="--reload" 
else
    RELOAD=""
fi

echo "CONFIG_PATH: $CONFIG_PATH"

command -v uvicorn >/dev/null 2>&1 || { echo >&2 "uvicorn not found"; exit 1; }

#& runna in background (se si leva, child_pid=$! rimane vuoto)
# PYTHONPATH=/home/crociere:/home/crociere/crew ENVIRONMENT=local uvicorn main:app --host 0.0.0.0 $RELOAD &
PYTHONPATH=/home/crociere:/home/crociere/crew ENVIRONMENT=$ENVIRONMENT uvicorn main:app --host 0.0.0.0 $RELOAD &


child_pid=$!
wait "$child_pid"