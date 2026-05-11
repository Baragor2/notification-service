#!/bin/sh
set -e

echo "Waiting for database..."
until python - <<'PYEOF'
import psycopg2, os, sys
try:
    psycopg2.connect(
        host=os.environ["POSTGRES__HOST"],
        port=os.environ.get("POSTGRES__PORT", 5432),
        user=os.environ["POSTGRES__USER"],
        password=os.environ["POSTGRES__PASSWORD"],
        dbname=os.environ["POSTGRES__NAME"],
    ).close()
    sys.exit(0)
except Exception:
    sys.exit(1)
PYEOF
do
    sleep 1
done
echo "Database is ready."

exec "$@"
