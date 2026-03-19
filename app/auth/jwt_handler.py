from datetime import datetime, timedelta
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError


# CONFIG


SECRET_KEY = "CHANGE_ME_TO_SOMETHING_LONG_AND_SECRET"  # Recomand să îl pui în .env
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 12

# Acesta determină apariția input-ului "Bearer <token>" în Swagger ✔
security = HTTPBearer()



# TOKEN CREATION


def create_access_token(data: dict) -> str:
    """
    Creează un JWT token cu payload-ul dat.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt



# TOKEN VALIDATION


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    """
    Preia tokenul din header și validează-l.
    Returnează user_id extras din JWT.
    """
    token = credentials.credentials  # DOAR tokenul, fără "Bearer "

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return int(user_id)

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
