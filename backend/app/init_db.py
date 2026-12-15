import asyncio

from .database import ensure_database_schema


async def main() -> None:
    await ensure_database_schema()
    print("Schéma SQLite LIGUËËY créé/vérifié.")


if __name__ == "__main__":
    asyncio.run(main())
