"""Load the normalized IMDb dataset during PostgreSQL's first initialization."""

import csv
import os
from decimal import Decimal
from pathlib import Path

import psycopg2


DATA_FILE = Path("/docker-entrypoint-initdb.d/messy_IMDB_dataset.csv")


def split_values(value: str) -> list[str]:
    """Match the notebook's comma split followed by whitespace trimming."""
    return [item.strip() for item in value.split(",") if item.strip()]


def optional_int(value: str) -> int | None:
    value = value.strip()
    return int(value) if value else None


def read_movies() -> list[dict[str, object]]:
    # The notebook reads this semicolon-delimited file as Windows-1252 and
    # removes its intentionally blank, unnamed column.
    with DATA_FILE.open(encoding="cp1252", newline="") as csv_file:
        reader = csv.DictReader(csv_file, delimiter=";")
        movies = []
        for row in reader:
            movies.append(
                {
                    "id": row["Title ID"].strip(),
                    "title": row["Original Title"].strip(),
                    "release_year": int(row["Release year"][:4]),
                    "genres": split_values(row["Genre"]),
                    "duration": optional_int(row["Duration"]),
                    "country": row["Country"].strip(),
                    "content_rating": row["Content Rating"].strip(),
                    "directors": split_values(row["Director"]),
                    "income": Decimal(row["Income (Dollars)"].strip()),
                    "votes": int(row[" Votes "].strip()),
                    "score": Decimal(row["Score"].strip()),
                }
            )
    return movies


def main() -> None:
    movies = read_movies()
    connection = psycopg2.connect(
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        # The official image's temporary initialization server disables TCP
        # listening, so use PostgreSQL's local Unix socket instead.
        host="/var/run/postgresql",
    )

    with connection, connection.cursor() as cursor:
        for table, column, values in (
            ("genres", "name", {genre for movie in movies for genre in movie["genres"]}),
            ("directors", "name", {director for movie in movies for director in movie["directors"]}),
            ("content_ratings", "rating", {movie["content_rating"] for movie in movies}),
            ("countries", "name", {movie["country"] for movie in movies}),
        ):
            cursor.executemany(
                f"INSERT INTO {table} ({column}) VALUES (%s) ON CONFLICT ({column}) DO NOTHING",
                [(value,) for value in values],
            )

        cursor.executemany(
            """
            INSERT INTO movies
                (id, title, release_year, content_rating_id, country_id, duration, income, votes, score)
            VALUES
                (%(id)s, %(title)s, %(release_year)s,
                 (SELECT id FROM content_ratings WHERE rating = %(content_rating)s),
                 (SELECT id FROM countries WHERE name = %(country)s),
                 %(duration)s, %(income)s, %(votes)s, %(score)s)
            ON CONFLICT (id) DO NOTHING
            """,
            movies,
        )

        cursor.executemany(
            """
            INSERT INTO movie_genres (movie_id, genre_id)
            VALUES (%s, (SELECT id FROM genres WHERE name = %s))
            ON CONFLICT DO NOTHING
            """,
            [(movie["id"], genre) for movie in movies for genre in movie["genres"]],
        )
        cursor.executemany(
            """
            INSERT INTO movie_directors (movie_id, director_id)
            VALUES (%s, (SELECT id FROM directors WHERE name = %s))
            ON CONFLICT DO NOTHING
            """,
            [(movie["id"], director) for movie in movies for director in movie["directors"]],
        )

    connection.close()
    print(f"Imported {len(movies)} movies into PostgreSQL.")


if __name__ == "__main__":
    main()
