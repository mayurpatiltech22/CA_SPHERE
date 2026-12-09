from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr

from shared.authentication import (
    register_user,
    login_user,
    get_current_user_context
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# ==========================================
# REQUEST MODELS
# ==========================================

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ==========================================
# REGISTER
# ==========================================

@router.post("/register")
def register(data: RegisterRequest):

    try:
        return register_user(
            data.email,
            data.password,
            data.full_name
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# ==========================================
# LOGIN
# ==========================================

@router.post("/login")
def login(data: LoginRequest):

    try:
        return login_user(
            data.email,
            data.password
        )

    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=str(e)
        )


# ==========================================
# CURRENT AUTHENTICATED USER
# ==========================================

@router.get("/me")
def get_me(
    context: dict = Depends(get_current_user_context)
):

    return {
        "success": True,
        "message": "Authentication successful",
        "user": context["user"]
    }

@router.get("/test-database")
def test_database(context: dict = Depends(get_current_user_context)):
    try:
        user = context["user"]
        supabase = context["supabase"]

        response = (
            supabase.table("profiles")
            .select("*")
            .eq("id", user["id"])
            .execute()
        )

        return {
            "success": True,
            "message": "Authenticated database access working!",
            "user_id": user["id"],
            "profile": response.data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database test failed: {str(e)}"
        )