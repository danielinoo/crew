from datetime import datetime, timedelta, timezone
from typing import Tuple
from jose import jwt
import bcrypt
from database.database_manager import SECRET_KEY

#Crea un contesto di hashing con algoritmo bcrypt.
# ALGORITM l’algoritmo HMAC usato per firmare i JWT.
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30
# subject: un dizionario con i dati da codificare (es. ID utente)
# expires_delta: scadenza opzionale del token
def create_access_token(subject: dict, expires_delta: timedelta = None) -> Tuple[str, datetime]:
    #calcolo data scadenza token
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    #scadenza token
    payload = {"exp": int(expire.timestamp()), **subject}
    #crea token e ritorna tupla con (token,dataScandeza)
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt, expire

#Confronta una password semplice con quella hashata.
def verify_password(user_password: str, hashed_password: str) -> bool:
    # encoding user password
    user_bytes = user_password.encode('utf-8')
    # checking password
    result = bcrypt.checkpw(user_bytes, hashed_password.encode("utf-8"))
    return result

#restituisce versione hash della password
def get_password_hash(password: str) -> str:
    # converting password to array of bytes
    pass_bytes = password.encode('utf-8')
    # generating the salt
    salt = bcrypt.gensalt()
    # Hashing the password
    pass_hash = bcrypt.hashpw(pass_bytes, salt)
    #cambia il formato da bytes a stringa
    return pass_hash.decode('utf-8')