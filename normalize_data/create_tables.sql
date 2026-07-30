CREATE TABLE IF NOT EXISTS genres (
    id INTEGER PRIMARY KEY NOT NULL,
    name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS directors (
    id INTEGER PRIMARY KEY NOT NULL,
    name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS countries (
    id INTEGER PRIMARY KEY NOT NULL,
    name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS content_ratings (
    id INTEGER PRIMARY KEY NOT NULL,
    rating VARCHAR(10) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS movies (
    id VARCHAR(36) PRIMARY KEY NOT NULL,
    title VARCHAR(255) NOT NULL,
    release_year INT NOT NULL,
    duration INT,
    country_id INT REFERENCES countries(id),
    content_rating_id INT REFERENCES content_ratings(id),
    income DECIMAL(15, 2) NOT NULL,
    votes INT NOT NULL,
    score DECIMAL(3, 1) NOT NULL,
    UNIQUE (title, release_year)
);

CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id VARCHAR(36) NOT NULL REFERENCES movies(id),
    genre_id INT NOT NULL REFERENCES genres(id),
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE IF NOT EXISTS movie_directors (
    movie_id VARCHAR(36) NOT NULL REFERENCES movies(id),
    director_id INT NOT NULL REFERENCES directors(id),
    PRIMARY KEY (movie_id, director_id)
);
