CREATE TABLE entries (
    id SERIAL PRIMARY KEY,
    user_id BIGINT,
    date DATE,
    mood INT,
    work FLOAT,
    sleep FLOAT,
    UNIQUE(user_id, date)
);