import os

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/health")
def health():
    try:
        with psycopg.connect(
            host=os.environ["DB_HOST"],
            port=int(os.environ.get("DB_PORT", "5432")),
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=3,
        ) as connection:
            answer = connection.execute("SELECT 1").fetchone()
    except psycopg.OperationalError as exc:
        raise HTTPException(503, "database unavailable") from exc
    return {"database": answer[0]}
