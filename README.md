# Koelkast

A task manager API: projects, tasks and users. "Koelkast" is Dutch for "fridge", the place where every family sticks its to-do list.

## Run it

Start PostgreSQL in Docker (only needed once):

```bash
docker run -d \
  --name koelkast-db \
  -e POSTGRES_PASSWORD=koelkast \
  -e POSTGRES_DB=koelkast \
  -p 127.0.0.1:5432:5432 \
  -v koelkast-data:/var/lib/postgresql/data \
  postgres:17-alpine
```

After a restart, `docker start koelkast-db` brings it back.

Then start the app:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo "SECRET_KEY=$(openssl rand -hex 32)" > .env
.venv/bin/alembic upgrade head
.venv/bin/fastapi dev
```

Then open http://127.0.0.1:8000/docs to try the API.

## Run the tests

Create a separate database for the tests (only needed once):

```bash
docker exec koelkast-db createdb -U postgres koelkast_test
```

Then run them:

```bash
.venv/bin/pytest
```
