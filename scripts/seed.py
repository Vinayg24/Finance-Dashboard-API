"""
Idempotent seed: creates admin user (if missing) and sample financial records when none exist.
Configure via environment variables (optional):
  SEED_ADMIN_EMAIL (default: admin@example.com)
  SEED_ADMIN_PASSWORD (default: ChangeMe123!)
  SEED_ADMIN_NAME (default: Admin User)
"""

import asyncio
import os
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import func, select

from app.core.security import hash_password
from app.db.session import async_session_factory
from app.models.financial_record import FinancialRecord, RecordType
from app.models.user import User, UserRole


async def run() -> None:
    admin_email = os.getenv("SEED_ADMIN_EMAIL", "admin@example.com").lower()
    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "ChangeMe123!")
    admin_name = os.getenv("SEED_ADMIN_NAME", "Admin User")

    async with async_session_factory() as session:
        result = await session.execute(select(User).where(User.email == admin_email))
        admin = result.scalar_one_or_none()

        if admin is None:
            admin = User(
                name=admin_name,
                email=admin_email,
                hashed_password=hash_password(admin_password),
                role=UserRole.admin,
                is_active=True,
            )
            session.add(admin)
            await session.flush()
            print(f"Created admin user: {admin_email}")
        else:
            print(f"Admin user already exists: {admin_email}")

        count_result = await session.execute(select(func.count()).select_from(FinancialRecord))
        total_records = int(count_result.scalar_one())
        if total_records > 0:
            print("Sample records already present; skipping seed data.")
            await session.commit()
            return

        samples = [
            FinancialRecord(
                amount=5000.0,
                type=RecordType.income,
                category="salary",
                date=date(2026, 1, 1),
                notes="January salary",
                created_by=admin.id,
                is_deleted=False,
            ),
            FinancialRecord(
                amount=120.50,
                type=RecordType.expense,
                category="groceries",
                date=date(2026, 1, 5),
                notes="Weekly shop",
                created_by=admin.id,
                is_deleted=False,
            ),
            FinancialRecord(
                amount=800.0,
                type=RecordType.income,
                category="freelance",
                date=date(2026, 2, 10),
                notes="Contract work",
                created_by=admin.id,
                is_deleted=False,
            ),
            FinancialRecord(
                amount=45.0,
                type=RecordType.expense,
                category="transport",
                date=date(2026, 2, 12),
                notes=None,
                created_by=admin.id,
                is_deleted=False,
            ),
        ]
        session.add_all(samples)
        await session.commit()
        print(f"Inserted {len(samples)} sample financial records.")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
