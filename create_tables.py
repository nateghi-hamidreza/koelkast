from main import connect

with connect() as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            project_id INTEGER NOT NULL REFERENCES projects (id),
            title TEXT NOT NULL
        )
    """)

print("Tables are ready")
