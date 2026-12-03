-- Run this file once in pgAdmin (Query Tool) on the database "univdb"

CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    specialties INTEGER,
    students INTEGER,
    teachers INTEGER,
    graduates INTEGER,
    doctorants INTEGER
);

CREATE TABLE IF NOT EXISTS announcements (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_pinned BOOLEAN DEFAULT FALSE
);

INSERT INTO departments (name, description, specialties, students, teachers, graduates, doctorants) VALUES
('Computer Science', 'Programming, networks, databases, cloud computing and artificial intelligence.', 12, 2722, 20, 20, 20),
('Mathematics', 'Algebra, analysis, probability, statistics and applied mathematics.', 14, 1012, 20, 197, 20),
('Biology', 'Cell biology, genetics, ecology, microbiology and biotechnology.', 25, 2512, 20, 1216, 20);

INSERT INTO announcements (title, content, is_pinned) VALUES
('Registration is open', 'Registration for the new semester is open until the end of the month. Bring your ID and your last transcript to the administration office.', TRUE),
('Library opening hours', 'The central library is now open from 8:00 to 20:00, Sunday to Thursday.', FALSE),
('Exam schedule', 'The exam schedule will be published next week on this website.', FALSE);
