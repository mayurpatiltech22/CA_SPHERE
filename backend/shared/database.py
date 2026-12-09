import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from supabase import create_client, Client
from supabase.lib.client_options import SyncClientOptions


# ==========================================
# SUPABASE CONFIGURATION
# ==========================================

BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


def validate_supabase_config():

    if not SUPABASE_URL:
        raise ValueError(
            "SUPABASE_URL is missing in backend/.env"
        )

    if not SUPABASE_KEY:
        raise ValueError(
            "SUPABASE_KEY is missing in backend/.env"
        )


# ==========================================
# 1. SHARED BASE CLIENT
# ==========================================

@lru_cache(maxsize=1)
def get_supabase_client() -> Client:

    validate_supabase_config()

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# ==========================================
# 2. USER-SCOPED CLIENT
# ==========================================

def get_user_supabase_client(access_token: str) -> Client:
    """
    Create an independent Supabase client
    for an authenticated user.

    The user's JWT is attached to requests
    so Supabase RLS policies can identify
    the authenticated user.
    """

    validate_supabase_config()

    if not access_token:
        raise ValueError(
            "User access token is required"
        )

    options = SyncClientOptions(
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    user_client = create_client(
        SUPABASE_URL,
        SUPABASE_KEY,
        options=options
    )

    # Explicitly configure PostgREST authentication.
    user_client.postgrest.auth(access_token)

    return user_client