r"""Create or promote a HealthBridge AI administrator account in Supabase Auth and public.users.

Never hardcodes credentials. Pass --password or set ADMIN_PASSWORD in the environment.

Usage:
  .\.venv\Scripts\python.exe scripts\create_admin.py --email admin@healthbridge.in --password "..." --name "Mysuru Admin"
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

SERVER_DIR = Path(__file__).resolve().parent.parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from app import create_app  # noqa: E402
from app.integrations.supabase_client import get_supabase_client  # noqa: E402
from app.repositories.users_repo import UsersRepository  # noqa: E402


def create_or_promote_admin(email: str, password: str, display_name: str) -> str:
    email_clean = email.strip().lower()
    if not email_clean or "@" not in email_clean:
        raise ValueError("A valid admin email address is required.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")

    client = get_supabase_client()
    users_repo = UsersRepository()

    existing_users = client.auth.admin.list_users() or []
    existing = next(
        (u for u in existing_users if (getattr(u, "email", "") or "").lower() == email_clean),
        None,
    )

    if existing:
        uid = existing.id
        client.auth.admin.update_user_by_id(
            uid,
            {
                "password": password,
                "email_confirm": True,
                "app_metadata": {"role": "admin"},
                "user_metadata": {"display_name": display_name},
            },
        )
    else:
        created = client.auth.admin.create_user(
            {
                "email": email_clean,
                "password": password,
                "email_confirm": True,
                "app_metadata": {"role": "admin"},
                "user_metadata": {"display_name": display_name},
            }
        )
        uid = created.user.id

    users_repo.upsert(
        uid,
        {
            "displayName": display_name,
            "email": email_clean,
            "role": "admin",
            "preferredLanguage": "en",
            "district": "Mysuru",
            "status": "active",
        },
    )
    return uid


def main():
    parser = argparse.ArgumentParser(description="Create or promote a HealthBridge AI admin user.")
    parser.add_argument("--email", required=True, help="Admin login email address")
    parser.add_argument("--password", default=os.getenv("ADMIN_PASSWORD", ""), help="Admin password (min 6 chars)")
    parser.add_argument("--name", default="HealthBridge Admin", help="Admin display name")
    args = parser.parse_args()

    load_dotenv(SERVER_DIR / ".env")
    app = create_app()
    with app.app_context():
        uid = create_or_promote_admin(args.email, args.password, args.name)
        print(f"Admin account ready: {args.email.strip().lower()} (uid={uid})")


if __name__ == "__main__":
    main()
