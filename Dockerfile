#Recuperare immagine che ha python
FROM python:3.12-alpine AS builder 

#Installare pacchetti e dipendenze
RUN apk add -u py3-pip musl-dev gcc python3-dev build-base py3-cffi libffi libffi-dev postgresql-dev libc-dev bash sqlite libpq
#Creare il venv
RUN python3 -m venv /venv  

#Copiare il folder crew
COPY requirements.txt requirements.txt

#Runnare il venv e i requirements
RUN source /venv/bin/activate && pip3 install -r requirements.txt

#
RUN ln -s /usr/share/zoneinfo/Europe/Rome /etc/localtime

# -h indica la home -G aggiunge al gruppo -D disabilita password
RUN addgroup -g 1001 crociere && adduser -h /home/crociere -G crociere -D crociere
#Usa l'utente creato
USER crociere
RUN mkdir /home/crociere/bin /home/crociere/var

RUN echo -e 'alias ll="ls -la"\nsource /venv/bin/activate' >> /home/crociere/.bashrc
#change owner utente:gruppo folder
COPY --chown=crociere:crociere . /home/crociere/crew

#Variabile di environment
ARG CONFIG_PATH=.env
ENV CONFIG_PATH=$CONFIG_PATH

WORKDIR /home/crociere/crew/bin

CMD ["/bin/bash", "run.sh"]