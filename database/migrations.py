"""
Database Migration Utility
Menambahkan kolom baru ke tabel yang sudah ada tanpa menghapus data.
"""
from sqlalchemy import text
from database.database import engine
import asyncio


MIGRATIONS = [
    # Format: (nama, query cek kolom, query tambah kolom)
    (
        "users.exp",
        "SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='users' AND column_name='exp'",
        "ALTER TABLE users ADD COLUMN exp INT NOT NULL DEFAULT 0"
    ),
    (
        "users.streak_count",
        "SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='users' AND column_name='streak_count'",
        "ALTER TABLE users ADD COLUMN streak_count INT NOT NULL DEFAULT 0"
    ),
    (
        "users.last_active_date",
        "SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='users' AND column_name='last_active_date'",
        "ALTER TABLE users ADD COLUMN last_active_date DATETIME DEFAULT NULL"
    ),
]


async def run_migrations():
    """Run all pending column migrations safely."""
    async with engine.begin() as conn:
        for name, check_sql, alter_sql in MIGRATIONS:
            result = await conn.execute(text(check_sql))
            count = result.scalar()
            if count == 0:
                print(f"[MIGRATION] Adding column: {name}")
                await conn.execute(text(alter_sql))
                print(f"[MIGRATION] Done: {name}")
            else:
                print(f"[MIGRATION] Column already exists, skipping: {name}")


if __name__ == "__main__":
    asyncio.run(run_migrations())
