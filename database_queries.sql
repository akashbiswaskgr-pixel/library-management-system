CREATE DATABASE library_db;
\c library_db

CREATE TABLE authors (
    author_id SERIAL PRIMARY KEY,
    author_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE,
    country VARCHAR(100)
);


CREATE TABLE books (
        book_id SERIAL PRIMARY KEY,
        author_id INT NOT NULL,
        title VARCHAR(200) NOT NULL,
        category VARCHAR(100),
        publication_year INT CHECK (publication_year BETWEEN 1000 AND 2100),
        total_copies INT NOT NULL CHECK (total_copies >= 0),
        available_copies INT NOT NULL CHECK (available_copies >= 0),

        FOREIGN KEY (author_id)
            REFERENCES authors(author_id),

        CHECK (available_copies <= total_copies)
);


CREATE TABLE members (
    member_id SERIAL PRIMARY KEY,
    member_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE,
    address TEXT,
    join_date DATE DEFAULT CURRENT_DATE
);


CREATE TABLE borrowings (
    borrowing_id SERIAL PRIMARY KEY,
    member_id INT NOT NULL,
    book_id INT NOT NULL,
    borrowed_at DATE DEFAULT CURRENT_DATE,
    due_date DATE NOT NULL,
    returned_at DATE,

    FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CHECK (due_date >= borrowed_at),

    CHECK (
        returned_at IS NULL
        OR returned_at >= borrowed_at
    )
);

-- indexing 
CREATE INDEX idx_books_author
ON books(author_id);

CREATE INDEX idx_borrowings_member
ON borrowings(member_id);

CREATE INDEX idx_borrowings_book
ON borrowings(book_id);


-- inserting sample data
INSERT INTO authors (author_name, email, country)
VALUES
('Rabindranath Tagore', 'tagore@gmail.com', 'India'),
('R. K. Narayan', 'rknarayan@gmail.com', 'India'),
('Chetan Bhagat', 'chetan@gmail.com', 'India'),
('J. K. Rowling', 'rowling@gmail.com', 'United Kingdom'),
('George Orwell', 'orwell@gmail.com', 'United Kingdom');

INSERT INTO books
(author_id, title, category, publication_year, total_copies, available_copies)
VALUES
(1, 'Gitanjali', 'Poetry', 1910, 10, 10),
(2, 'Malgudi Days', 'Fiction', 1943, 8, 8),
(3, 'Five Point Someone', 'Fiction', 2004, 12, 12),
(4, 'Harry Potter and the Philosopher''s Stone', 'Fantasy', 1997, 15, 15),
(5, 'Animal Farm', 'Political Fiction', 1945, 10, 10);


INSERT INTO members
(member_name, email, phone, address)
VALUES
('Rahul Sharma', 'rahul@gmail.com', '9876543210', 'Kolkata'),
('Amit Das', 'amit@gmail.com', '9876543211', 'Madhyamgram'),
('Priya Roy', 'priya@gmail.com', '9876543212', 'Barasat'),
('Sneha Gupta', 'sneha@gmail.com', '9876543213', 'Dumdum'),
('Arjun Singh', 'arjun@gmail.com', '9876543214', 'Howrah'),
('Riya Sen', 'riya@gmail.com', '9876543215', 'Kolkata'),
('Karan Mehta', 'karan@gmail.com', '9876543216', 'Siliguri'),
('Ananya Bose', 'ananya@gmail.com', '9876543217', 'Barrackpore'),
('Sourav Paul', 'sourav@gmail.com', '9876543218', 'Naihati'),
('Pooja Das', 'pooja@gmail.com', '9876543219', 'Barasat');

INSERT INTO borrowings
(member_id, book_id, borrowed_at, due_date, returned_at)
VALUES
(1, 1, '2026-11-01', '2026-11-15', NULL),
(2, 2, '2026-11-02', '2026-11-16', '2026-11-10'),
(3, 3, '2026-11-03', '2026-11-17', NULL),
(4, 4, '2026-11-04', '2026-11-18', '2026-11-08'),
(5, 5, '2026-11-05', '2026-11-19', NULL);


-- Transaction query for borrowing a book
BEGIN;

WITH updated_book AS (
    UPDATE books
    SET available_copies = available_copies - 1
    WHERE book_id = 1
      AND available_copies > 0
    RETURNING book_id
)
INSERT INTO borrowings
(member_id, book_id, borrowed_at, due_date)
SELECT 1, book_id, CURRENT_DATE, CURRENT_DATE + 7
FROM updated_book;

COMMIT;