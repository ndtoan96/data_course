FROM docker.io/library/postgres:latest

# Install only what is needed for the one-time Python data import.
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-psycopg2 \
    && rm -rf /var/lib/apt/lists/*

# These values may be overridden with `docker run -e ...`.
ENV POSTGRES_DB=movies \
    POSTGRES_USER=ntoan \
    POSTGRES_PASSWORD=1234

# Files in this directory are run by the official PostgreSQL entrypoint only
# when the database volume is initialized for the first time.
COPY create_tables_postgres.sql /docker-entrypoint-initdb.d/01_create_tables.sql
COPY messy_IMDB_dataset.csv populate_data.py /docker-entrypoint-initdb.d/
COPY populate_data.sh /docker-entrypoint-initdb.d/02_populate_data.sh

RUN chmod 755 /docker-entrypoint-initdb.d/02_populate_data.sh
