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



#  def get_all(self,session: Session,include_relationships: Optional[List[str]] = None,exclude_fields: Optional[dict] = None,skip: int = 0,limit: int = 100) -> List[dict]:
#         query = session.query(self.model)

#         # Eager load delle relazioni richieste
#         if include_relationships:
#             for rel in include_relationships:
#                 attr = getattr(self.model, rel, None)
#                 if attr is not None:
#                     query = query.options(joinedload(attr))
#         records = query.offset(skip).limit(limit).all()
#         result = []

#         for record in records:
#             encoded = jsonable_encoder(record)  

#             if include_relationships:
#                 for rel in include_relationships:
#                     related_objs = getattr(record, rel)
#                     if isinstance(related_objs, list):
#                         encoded[rel] = [
#                             {
#                                 k: v for k, v in jsonable_encoder(obj).items()
#                                 if k not in (exclude_fields or {}).get(rel, [])
#                             } for obj in related_objs
#                         ]
#                     else:
#                         encoded[rel] = {
#                             k: v for k, v in jsonable_encoder(related_objs).items()
#                             if k not in (exclude_fields or {}).get(rel, [])
#                         } if related_objs else None

#             result.append(encoded)

#         return result
