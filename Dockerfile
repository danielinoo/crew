#Recuperare immagine che ha python
FROM python:3.12-alpine AS builder 

#Installare pacchetti e dipendenze
RUN apk add -u py3-pip musl-dev gcc python3-dev build-base py3-cffi libffi libffi-dev

#Creare il venv
RUN python3 -m venv .venv  

#Copiare il folder crew
COPY requirements.txt, /home/elenam/progettoTirocinio/crew

#Runnare il venv e i requirements
RUN source venv/bin/activate && pip install -r requirements.txt

#Variabile di environment
ENV CONFIG_PATH=

WORKDIR 

CMD [".venv/bin/fastapi", "dev", "main.py", "--host", "0.0.0.0", "--port", "8000"]