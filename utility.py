import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from env import SECREAT_KEY
from dotenv import load_dotenv
import os


load_dotenv()

secret_key = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Create JWT Token
def create_jwt_token(data: dict):
    print(data)
    print(secret_key)
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)
    return encoded_jwt

# Verify JWT Token
def verify_jwt_token(token: str):
    try:
        print("test :"+token)
        decoded_token = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
        print("Decode1 ",decoded_token["exp"])
        print("Decode 2", datetime.now().timestamp())
        return decoded_token if decoded_token["exp"] >= datetime.now().timestamp() else None
    except jwt.PyJWTError:
        print(jwt.PyJWTError)
        return None