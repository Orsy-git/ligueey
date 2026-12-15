import asyncio
from getpass import getpass

from sqlalchemy import select

from .database import SessionLocal
from .models import Role, User
from .security import hash_password


async def main() -> None:
    email = input("E-mail administrateur : ").strip().lower()
    password = getpass("Mot de passe super-admin (8 caractères minimum) : ")
    if len(password) < 8:
        raise SystemExit("Le mot de passe doit contenir au moins 8 caractères.")
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == email))
        if user is None:
            name = input("Nom complet : ").strip()
            user = User(email=email, full_name=name, role=Role.super_admin, admin_permissions=[])
            db.add(user)
        else:
            user.role = Role.super_admin
            user.admin_permissions = []
            user.must_change_password = False
            user.is_active = True
        user.password_hash = hash_password(password)
        await db.commit()
    print(f"Le compte {email} est maintenant super-admin et possède tous les droits.")


if __name__ == "__main__":
    asyncio.run(main())
