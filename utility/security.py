from datetime import datetime, timedelta, timezone
from typing import Tuple

#    HTTPAuthorizationCredentials e HTTPBearer gestiscono l'autenticazione con token Bearer.
from fastapi import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

#jose.jwt: libreria per codificare/decodificare JWT.
#passlib: per il hashing delle password.
from jose import jwt
import bcrypt
from database.database_manager import SECRET_KEY
from utility.exceptions import AuthError


#Crea un contesto di hashing con algoritmo bcrypt.
# ALGORITM l’algoritmo HMAC usato per firmare i JWT.

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30
# subject: un dizionario con i dati da codificare (es. ID utente)
# expires_delta: scadenza opzionale del token
def create_access_token(subject: dict, expires_delta: timedelta = None) -> Tuple[str, str]:
    #calcolo data scadenza token
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
   
    #scadenza token
    DATETIME_FORMAT: str = "%Y-%m-%dT%H:%M:%S"
    payload = {"exp": int(expire.timestamp()), **subject}
    #crea token e ritorna tubla con (token,dataScandezaFormattata)
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    expiration_datetime = expire.isoformat()
    return encoded_jwt, expiration_datetime

#Confronta una password semplice con quella hashata.
def verify_password(userPassword : str, hashed_password: str) -> bool:

    # encoding user password
    userBytes = userPassword.encode('utf-8')

    # checking password
    result = bcrypt.checkpw(userBytes, hashed_password.encode("utf-8"))

    return result



#restituisce versione hash della password
def get_password_hash(password: str) -> str:

    # converting password to array of bytes
    bytes = password.encode('utf-8')

    # generating the salt
    salt = bcrypt.gensalt()

    # Hashing the password
    hash = bcrypt.hashpw(bytes, salt)

    #cambia il formato da bytes a stringa
    return hash.decode('utf-8')


#decodifica token con chiave e algoritmo 
def decode_jwt(token: str) -> dict:
    try:
        decoded_token = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)

        #WVerifica che il token non sia scaduto confrontando exp 
        return decoded_token if decoded_token["exp"] >= int(round(datetime.now(datetime.timezone.utc).timestamp())) else None
    except Exception as e:
        return {}

#Estende HTTPBearer di FastAPI per usare JWT personalizzati
#con auto_error --> r fa sì che FastAPI lanci automaticamente un errore se manca l'autenticazione
class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)


    #intercetta la richiesta e estrae le credenziali (credentials)
    async def __call__(self, request: Request):
        credentials: HTTPAuthorizationCredentials = await super(JWTBearer, self).__call__(request)
        
        #controlli e ritorna il token
        if credentials:
            if not credentials.scheme == "Bearer":
                raise AuthError(detail="Invalid authentication scheme.")
            if not self.verify_jwt(credentials.credentials):
                raise AuthError(detail="Invalid token or expired token.")
            return credentials.credentials
        else:
            raise AuthError(detail="Invalid authorization code.")

    #controllo token
    def verify_jwt(self, jwt_token: str) -> bool:
        is_token_valid: bool = False
        try:
            payload = decode_jwt(jwt_token)
        except Exception as e:
            payload = None
        if payload:
            is_token_valid = True
        return is_token_valid