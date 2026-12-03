"""Crea un hotel y un usuario gerente de demostración para desarrollo local.

    python -m app.seed                       # gerente@demo.mx / demo-omnistay
    python -m app.seed --email yo@demo.mx --password otra

Si el usuario ya existe no hace nada, así que se puede correr varias veces.
"""

import argparse
import asyncio

from sqlalchemy import select

from app.core.db import SessionLocal, engine
from app.core.models import Hotel, Role, User
from app.core.security import hash_password


async def seed(email: str, password: str) -> None:
    async with SessionLocal() as session:
        if await session.scalar(select(User).where(User.email == email)):
            print(f"Ya existe {email}; no se cambió nada.")
            return
        hotel = Hotel(name="Hotel Demo")
        session.add(hotel)
        await session.flush()
        session.add(
            User(
                hotel_id=hotel.id,
                email=email,
                full_name="Gerente Demo",
                password_hash=hash_password(password),
                role=Role.GERENTE,
            )
        )
        await session.commit()
        print(f"Hotel Demo ({hotel.id}) y usuario {email} creados.")
    await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--email", default="gerente@demo.mx")
    parser.add_argument("--password", default="demo-omnistay")
    args = parser.parse_args()
    asyncio.run(seed(args.email, args.password))


if __name__ == "__main__":
    main()
