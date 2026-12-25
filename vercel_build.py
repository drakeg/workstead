"""Runs while Vercel builds. Only a production build changes the database."""
import os
import subprocess
import sys

if os.getenv("VERCEL_ENV") != "production":
    print("Not a production build: database left alone.")
elif not (os.getenv("DB_HOST") or os.getenv("PGHOST")):
    print("No database connected yet: nothing to migrate.")
else:
    env = dict(os.environ)
    # Schema changes need a direct connection, not the pool.
    if not env.get("DB_HOST") and env.get("PGHOST_UNPOOLED"):
        env["PGHOST"] = env["PGHOST_UNPOOLED"]
    sys.exit(subprocess.call([sys.executable, "manage.py", "migrate", "--noinput"], env=env))
