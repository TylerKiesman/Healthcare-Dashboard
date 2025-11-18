from typing import Optional
from sqlalchemy import select, update, and_
from .database import async_session
from .models import physicians, messages
from . import schemas
from . import policies
import datetime


async def get_physicians(state: Optional[str] = None, specialty: Optional[str] = None):
    async with async_session() as session:
        stmt = select(physicians)
        conditions = []
        if state:
            conditions.append(physicians.c.state == state)
        if specialty:
            conditions.append(physicians.c.specialty == specialty)
        if conditions:
            stmt = stmt.where(and_(*conditions))
        result = await session.execute(stmt)
        rows = result.fetchall()
        return [schemas.Physician(**dict(r._mapping)) for r in rows]


def _to_aware_datetime(dt_val):
    """Normalize date/datetime to an aware datetime in UTC."""
    if dt_val is None:
        return None
    if isinstance(dt_val, datetime.datetime):
        if dt_val.tzinfo is None:
            return dt_val.replace(tzinfo=datetime.timezone.utc)
        return dt_val
    return dt_val


async def get_messages(physician_id: Optional[int] = None, start_date: Optional[datetime.datetime] = None, 
    end_date: Optional[datetime.datetime] = None):
    async with async_session() as session:
        stmt = select(messages)
        conditions = []
        if physician_id:
            conditions.append(messages.c.physician_id == physician_id)
        start_dt = _to_aware_datetime(start_date)
        end_dt = _to_aware_datetime(end_date)
        if start_dt:
            conditions.append(messages.c.timestamp >= start_dt)
        if end_dt:
            conditions.append(messages.c.timestamp <= end_dt)
        if conditions:
            stmt = stmt.where(and_(*conditions))
        result = await session.execute(stmt)
        rows = result.fetchall()
        return [schemas.Message(**dict(r._mapping)) for r in rows]


async def classify_message(message_id: int) -> tuple[bool, list[str]]:
    async with async_session() as session:
        # Fetch the original message
        result = await session.execute(select(messages).where(messages.c.message_id == message_id))
        row = result.fetchone()
        if not row:
            return False, []

        orig = dict(row._mapping)

        # Apply compliance policies to the message dict
        edited = policies.apply_policies_to_message(orig)
        
        # Extract triggered rules before removing internal field
        triggered_rules = edited.pop("_triggered_rules", [])

        # If policies changed any fields, persist the changes
        changes = {k: v for k, v in edited.items() if orig.get(k) != v}
        if changes:
            await session.execute(
                update(messages).where(messages.c.message_id == message_id).values(**changes)
            )
            await session.commit()

        return True, triggered_rules
