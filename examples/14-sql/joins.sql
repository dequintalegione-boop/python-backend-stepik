PRAGMA foreign_keys = ON;
CREATE TABLE slots (code TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL);
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY,
    slot_code TEXT NOT NULL REFERENCES slots(code),
    student TEXT NOT NULL
);
INSERT INTO slots VALUES ('Y01', 'Йога'), ('S01', 'Растяжка');
INSERT INTO bookings VALUES (10, 'Y01', 'Аня'), (11, 'Y01', 'Борис');
SELECT s.code, s.title, b.student
FROM slots AS s
LEFT JOIN bookings AS b ON b.slot_code = s.code
ORDER BY s.code, b.id;
