# Ticketytak

## Run with Docker

Build and start the production server:

```sh
docker compose up --build -d
```

The app is available at <http://localhost:8000>. Check its status and logs with:

```sh
docker compose ps
docker compose logs -f app
```

Stop it with `docker compose down`. The SQLite database is stored in the named
volume `ticketytak-data`, so it survives container replacement. To use another
database location, set `DATABASE_URL`; the default container value is
`sqlite:////app/data/tickets.db`.

The container runs Uvicorn directly rather than FastAPI's development server.
It intentionally uses one worker because SQLite does not benefit safely from
multiple application worker processes. If the app is moved to PostgreSQL, the
container command can be overridden to add `--workers N`.

For production on the public internet, put the service behind a TLS-terminating
reverse proxy or load balancer. The container accepts forwarded proxy headers.
