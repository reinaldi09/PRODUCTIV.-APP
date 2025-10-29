from jose import jwt, JWTError
from fastapi import Header, HTTPException, Depends

# You need the actual Supabase JWT secret from your project settings
SUPABASE_JWT_SECRET =  "QGVwOyRhn7v3+TowizyFRmiiLQ9PX2GoCvMpFVQEfRhJgZaOT0rH7NchKNiYXvgO4JahBorZvSxb++ec3PHq1g=="

def get_current_user(authorization: str = Header(None)):
    print("🔍 get_current_user called with authorization:", authorization[:50] if authorization else "None")
    if not authorization:
        print("❌ No authorization header")
        raise HTTPException(status_code=401, detail="Authorization header missing")

    try:
        # Extract token from "Bearer <token>" format
        scheme, token = authorization.split()
        print("🔍 Token diterima:", token[:50], "...")
        if scheme.lower() != "bearer":
            print("❌ Invalid auth scheme:", scheme)
            raise HTTPException(status_code=401, detail="Invalid auth scheme")

        # Decode the JWT
        payload = jwt.decode(token, SUPABASE_JWT_SECRET, algorithms=["HS256"], audience="authenticated",)
        user_id = payload.get("sub")
        print("✅ Decoded user_id:", user_id)

        if not user_id:
            print("❌ No user_id in payload")
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return user_id

    except JWTError as e:
        print("❌ JWT Decode error:", e)
        raise HTTPException(status_code=401, detail="Invalid auth token")
    except ValueError as e:
        print("❌ Value error:", e)
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

