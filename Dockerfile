# Recupera l'immagine base Python
FROM python:3.12-alpine AS builder

# Installa pacchetti e dipendenze (ordinati alfabeticamente)
RUN apk add -u \
    bash \
    build-base \
    gcc \
    libc-dev \
    libffi \
    libffi-dev \
    libpq \
    musl-dev \
    postgresql-dev \
    py3-cffi \
    py3-pip \
    python3-dev \
    sqlite \
 && python3 -m venv /venv

# Copia il file dei requirements
COPY requirements.txt requirements.txt

# Attiva il venv e installa le dipendenze
RUN source /venv/bin/activate \
 && pip3 install -r requirements.txt \
 && ln -s /usr/share/zoneinfo/Europe/Rome /etc/localtime \
 && addgroup -g 1001 crociere \
 && adduser -D -G crociere -h /home/crociere crociere

# Usa l'utente creato
USER crociere

# Crea cartelle di lavoro e imposta alias
RUN mkdir -p /home/crociere/bin /home/crociere/var \
 && echo -e 'alias ll="ls -la"\nsource /venv/bin/activate' >> /home/crociere/.bashrc

# Copia i file del progetto con i permessi corretti
COPY --chown=crociere:crociere . /home/crociere/crew

# Variabile di environment
ARG CONFIG_PATH=.env
ENV CONFIG_PATH=$CONFIG_PATH

# Imposta la working directory
WORKDIR /home/crociere/crew/bin

# Comando di avvio
CMD ["/bin/bash", "run.sh"]
