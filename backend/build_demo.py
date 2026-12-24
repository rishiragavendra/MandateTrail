"""Vercel build step: create the sandbox every server instance starts from."""
import os
import shutil

shutil.rmtree('demo_data', ignore_errors=True)
os.environ['DATA_DIR'] = 'demo_data'
os.environ.pop('DATABASE_URL', None)

from app.db import Base, engine  # noqa: E402
from app.main import seed  # noqa: E402

Base.metadata.create_all(engine)
seed()
with engine.connect() as conn:
    conn.exec_driver_sql('PRAGMA wal_checkpoint(TRUNCATE)')
engine.dispose()
os.remove('demo_data/DEMO_CREDENTIALS.txt')  # nobody signs in with it on the public demo
print('Demo sandbox ready')
