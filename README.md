# Koelkast

A task manager API: projects, tasks and users. "Koelkast" is Dutch for "fridge", the place where every family sticks its to-do list.

## Run it

You need Docker.

```bash
echo "SECRET_KEY=$(openssl rand -hex 32)" > .env
docker compose up --build
```

Then open http://127.0.0.1:8001/docs to try the API.

## Work on the code

Start only the database in Docker, and run the app on your own computer. It restarts after every change.

```bash
docker compose up -d db
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head
.venv/bin/fastapi dev
```

Then open http://127.0.0.1:8000/docs.

## Run the tests

Create a separate database for the tests (only needed once):

```bash
docker exec koelkast-db createdb -U postgres koelkast_test
```

Then run them:

```bash
.venv/bin/pytest
```
