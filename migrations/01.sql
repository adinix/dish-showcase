CREATE TABLE dishes(
    id BIGSERIAL PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    category TEXT,
    description TEXT,
    created_at DATE
);

CREATE TABLE admins(
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE TABLE dish_images(
    id BIGSERIAL PRIMARY KEY,
    dish_id INTEGER NOT NULL,
    FOREIGN KEY(dish_id) REFERENCES dishes(id) ON DELETE CASCADE,
    file_path TEXT
);
