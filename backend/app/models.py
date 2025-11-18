from sqlalchemy import Table, Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Float
from .database import metadata

physicians = Table(
    "physicians",
    metadata,
    Column("physician_id", Integer, primary_key=True),
    Column("npi", Integer, unique=True, nullable=False),
    Column("first_name", String, nullable=False),
    Column("last_name", String, nullable=False),
    Column("specialty", String, nullable=True),
    Column("state", String, nullable=False),
    Column("consent_opt_in", Boolean, nullable=False),
    Column("preferred_channel", String, nullable=False),
)


users = Table(
    "users",
    metadata,
    Column("user_id", Integer, primary_key=True),
    Column("username", String, unique=True, nullable=False),
    Column("password_hash", String, nullable=False),
)

messages = Table(
    "messages",
    metadata,
    Column("message_id", Integer, primary_key=True),
    Column("physician_id", Integer, ForeignKey("physicians.physician_id"), nullable=False),
    Column("channel", String, nullable=False),
    Column("direction", String, nullable=False),
    Column("timestamp", DateTime(timezone=True), nullable=False),
    Column("message_text", Text, nullable=False),
    Column("campaign_id", String, nullable=False),
    Column("topic", String, nullable=False),
    Column("compliance_tag", String, nullable=False),
    Column("sentiment", String, nullable=False),
    Column("delivery_status", String, nullable=False),
    Column("response_latency_sec", Float, nullable=True),
)
