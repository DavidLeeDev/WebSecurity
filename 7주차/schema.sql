DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
);

INSERT INTO users (username, password, role) VALUES
('alice', 'alice123', 'student'),
('bob', 'bob123', 'teacher'),
('admin', 'admin123', 'admin');
