"""Entry point on Vercel. The deployed files are read-only, so work on a copy in /tmp."""
import os
import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / 'demo_data'
WORK = Path(os.environ.get('MANDATETRAIL_WORK_DIR', '/tmp/mandatetrail'))
if not WORK.exists():
    fresh = WORK.with_name(WORK.name + '.new')
    shutil.rmtree(fresh, ignore_errors=True)
    shutil.copytree(SOURCE, fresh)
    fresh.rename(WORK)
os.environ['DATA_DIR'] = str(WORK)

from app.main import app  # noqa: E402,F401
