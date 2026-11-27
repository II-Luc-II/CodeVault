from sqlalchemy import inspect, text

from database.connection import engine


def migrate_database():

    with engine.begin() as connection:

        inspector = inspect(connection)

        if not inspector.has_table("categories"):
            return

        columns = {
            column["name"]
            for column in inspector.get_columns("categories")
        }

        if "parent_id" not in columns:

            connection.execute(
                text("""
                    ALTER TABLE categories
                    ADD COLUMN parent_id INTEGER
                    REFERENCES categories(id)
                """)
            )

            print("Migration : parent_id ajouté.")

        else:

            print("Base de données à jour.")