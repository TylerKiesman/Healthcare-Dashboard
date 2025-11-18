#!/usr/bin/env sh
set -e

echo "Waiting for database to be ready..."
python - <<'PY'
import os, asyncio, sys
import asyncpg

dsn = os.environ.get('DATABASE_URL')
if not dsn:
    user = os.environ.get('DB_USER','postgres')
    pwd = os.environ.get('DB_PASSWORD','password')
    host = os.environ.get('DB_HOST','db')
    port = os.environ.get('DB_PORT','5432')
    name = os.environ.get('DB_NAME','healthcare')
    dsn = f'postgresql://{user}:{pwd}@{host}:{port}/{name}'

# asyncpg accepts postgresql:// URLs (without +asyncpg)
dsn = dsn.replace('+asyncpg','')

async def wait():
    for i in range(60):
        try:
            conn = await asyncpg.connect(dsn)
            await conn.close()
            print('database is ready')
            return
        except Exception as e:
            print('waiting for db...', e)
            await asyncio.sleep(1)
    sys.exit(1)

asyncio.run(wait())
PY

echo "Initializing DB schema and loading CSV data"
python scripts/init_db.py

echo "Database ready. Running initialization..."
# Create default user if env vars provided
if [ -n "$DEFAULT_USER" ] && [ -n "$DEFAULT_PASSWORD" ]; then
  echo "Creating default user $DEFAULT_USER"
  python scripts/create_user.py --username "$DEFAULT_USER" --password "$DEFAULT_PASSWORD" || true
fi

echo "Starting server"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
