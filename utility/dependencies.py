from fastapi import Depends,Cookie, Request
from jose import jwt,JWTError
from typing import Annotated
from datetime import datetime,timezone

from database.database_manager import SECRET_KEY


from utility.exceptions import AuthError, Forbidden
from utility.security import ALGORITHM
from schema.auth_schema import UserSchema
from repository.user_repository import UserRepository
from database.database_manager import db_manager

repository = UserRepository()

async def get_current_user(request: Request, session: Annotated[str | None, Cookie()] = None) -> UserSchema | None:
    #controllo se il token è presente
    if not session:
        raise AuthError("Token non presente")

    #decodifica token
    try:
        token_dec = jwt.decode(session,SECRET_KEY,algorithms=[ALGORITHM])
        #controllo se è valido (exp)
        if token_dec["exp"] <= int(round(datetime.now(timezone.utc).timestamp())):
            raise AuthError("token scaduto")

        print(f"Token id: {token_dec['email']}")
            #chiamo db per trovare l' utente
        with db_manager.get_session() as db_session:
            user = repository.get_by_email(db_session, email=token_dec["email"])
            if not user:
                raise AuthError("utente non trovato")

    except JWTError as e:
        raise AuthError(f"Token non valido:{e} ")

    request.state.user = user
    return user
    
def is_user_authorized(role: str) -> UserSchema | None:
    def dependency(session: session_user):
        print(f"This is the request state user: {session.type_user} AND role passed: {role}")
        if session.type_user == role or session.type_user == "admin":
            return session
        else:
            raise Forbidden("Utente non autorizzato")
    return dependency

session_user = Annotated[UserSchema | None, Depends(get_current_user)]
