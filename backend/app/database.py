from collections.abc import AsyncIterator
from pathlib import Path

from sqlalchemy import URL, event, inspect
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

DATABASE_PATH = Path(__file__).resolve().parents[1] / "ace.db"
engine = create_async_engine(URL.create("sqlite+aiosqlite", database=str(DATABASE_PATH)))


@event.listens_for(engine.sync_engine, "connect")
def enable_sqlite_foreign_keys(connection, _connection_record) -> None:
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def ensure_database_schema(database_engine: AsyncEngine = engine) -> None:
    from .models import Base

    async with database_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
        user_columns = await connection.run_sync(
            lambda sync_connection: {
                column["name"] for column in inspect(sync_connection).get_columns("users")
            }
        )
        new_columns = {
            "sex": "VARCHAR(40)",
            "birth_year": "INTEGER",
            "address": "VARCHAR(500)",
            "region": "VARCHAR(60)",
            "city": "VARCHAR(120)",
            "neighborhood": "VARCHAR(120)",
            "professional_situation": "VARCHAR(60)",
            "profile_type": "VARCHAR(30) NOT NULL DEFAULT 'entrepreneur'",
            "recruiter_approved": "BOOLEAN NOT NULL DEFAULT 0",
        }
        for column, sql_type in new_columns.items():
            if column not in user_columns:
                await connection.exec_driver_sql(
                    f"ALTER TABLE users ADD COLUMN {column} {sql_type}"
                )
        document_columns = await connection.run_sync(
            lambda sync_connection: {
                column["name"] for column in inspect(sync_connection).get_columns("project_documents")
            }
        )
        if "category" not in document_columns:
            await connection.exec_driver_sql(
                "ALTER TABLE project_documents ADD COLUMN category VARCHAR(50)"
            )
        support_columns = await connection.run_sync(
            lambda sync_connection: {
                column["name"] for column in inspect(sync_connection).get_columns("support_requests")
            }
        )
        if "related_project_id" not in support_columns:
            await connection.exec_driver_sql(
                "ALTER TABLE support_requests ADD COLUMN related_project_id CHAR(32)"
            )
        if "details" not in support_columns:
            await connection.exec_driver_sql(
                "ALTER TABLE support_requests ADD COLUMN details JSON"
            )


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
