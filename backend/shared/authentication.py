import os

from pathlib import Path
from dotenv import load_dotenv

from supabase import create_client

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from shared.database import get_user_supabase_client


# ==========================================
# SUPABASE CONFIGURATION
# ==========================================

BACKEND_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BACKEND_DIR / ".env",
    override=True
)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


# ==========================================
# FASTAPI AUTHENTICATION
# ==========================================

security = HTTPBearer(auto_error=False)


def get_auth_client():

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Supabase authentication configuration missing"
        )

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# ==========================================
# 1. USER REGISTRATION
# ==========================================

def register_user(email, password, full_name):

    if not email or not password or not full_name:
        raise ValueError(
            "Email, password and full name are required"
        )

    client = get_auth_client()

    response = client.auth.sign_up({
        "email": email.strip().lower(),
        "password": password,
        "options": {
            "data": {
                "full_name": full_name.strip()
            }
        }
    })

    user = response.user
    session = response.session

    if not user:
        raise Exception(
            "Registration failed: user was not created"
        )

    return {
        "success": True,
        "message": (
            "Registration successful. "
            "Check your email for verification if required."
        ),
        "user": {
            "id": str(user.id),
            "email": user.email
        },
        "session": {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token
        } if session else None
    }


# ==========================================
# 2. USER LOGIN
# ==========================================

def login_user(email, password):

    if not email or not password:
        raise ValueError(
            "Email and password are required"
        )

    client = get_auth_client()

    response = client.auth.sign_in_with_password({
        "email": email.strip().lower(),
        "password": password
    })

    user = response.user
    session = response.session

    if not user or not session:
        raise Exception(
            "Login failed: no authenticated session returned"
        )

    return {
        "success": True,
        "message": "Login successful",
        "user": {
            "id": str(user.id),
            "email": user.email
        },
        "session": {
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "expires_at": session.expires_at
        }
    }


# ==========================================
# 3. ACCESS TOKEN VERIFICATION
# ==========================================

def verify_access_token(access_token):

    if not access_token:
        raise ValueError(
            "Access token is required"
        )

    client = get_auth_client()

    response = client.auth.get_user(access_token)

    user = response.user

    if not user:
        raise ValueError(
            "Invalid access token"
        )

    return {
        "id": str(user.id),
        "email": user.email,
        "user_metadata": user.user_metadata or {}
    }


# ==========================================
# 4. GET AUTHENTICATED USER
# ==========================================

def get_authenticated_user(access_token):

    user = verify_access_token(access_token)

    return {
        "success": True,
        "user": user
    }


# ==========================================
# 5. FASTAPI AUTHENTICATION DEPENDENCY
# ==========================================

def get_current_user_context(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Verify the incoming Bearer token and
    create a user-scoped Supabase client.

    Use this dependency in protected API routes.
    """

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = credentials.credentials

    try:

        user = verify_access_token(access_token)

        supabase = get_user_supabase_client(access_token)

        return {
    "user": user,
    "supabase": supabase,
    "access_token": access_token
}
    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )