# Library Management System

This is a simple Python and PostgreSQL project for managing a small library. It uses a menu in the terminal to find books and library members.

## Features

- Find books by entering an author name
- Show members who have overdue books
- Show the top 3 most-borrowed books
- Show members who have never borrowed any book
- Add random members with data from `randomuser.me`

## Database Tables

The project uses four PostgreSQL tables:

- `authors` - Author names and countries
- `books` - Book details, categories, and copy counts
- `members` - Library member details
- `borrowings` - Records of borrowed and returned books

## Table Relationships

```mermaid
erDiagram
    AUTHORS ||--o{ BOOKS : writes
    MEMBERS ||--o{ BORROWINGS : has
    BOOKS ||--o{ BORROWINGS : appears_in
```

The SQL file also creates indexes and sample data.

## Indexing and `EXPLAIN ANALYZE`

The attached plans compare a lookup for `members.address = 'Kolkata'` before
and after creating an index. The table has an `address` column, not a separate
`city` column.

Create the index and run the same lookup with:

```sql
CREATE INDEX IF NOT EXISTS idx_address_members ON members(address);

EXPLAIN ANALYZE
SELECT * FROM members
WHERE address = 'Kolkata';
```

Before indexing, PostgreSQL used a sequential scan with an estimated total
cost of `27.05` and removed 1,042 rows during filtering. The reported execution
time was `0.159 ms`.

![EXPLAIN ANALYZE plan before indexing](before_indexing.jpeg)

After indexing, PostgreSQL used `idx_address_members` with a bitmap index scan.
The estimated cost was `4.29..10.05`. The reported execution time was
`0.180 ms`.

![EXPLAIN ANALYZE plan after indexing](after_indexing.jpeg)

The index lowered the planner's estimated cost and changed the plan to use the
index, but these screenshots do not show a lower measured execution time. With
such a small dataset, timings can be noisy; benchmark on representative data
before drawing conclusions about actual speed.

## Requirements

Install these tools before starting:

- Python 3.10 or later
- PostgreSQL
- `pip`, the Python package installer

The Python packages used in this project are listed in `requirements.txt`.

## 1. Download the Project

Open a terminal inside the project folder:

```text
d:\library-management-system
```

## 2. Create a Python Virtual Environment

Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate
```

PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

## 3. Install Python Packages

With the virtual environment active, run:

```bat
pip install -r requirements.txt
```

## 4. Set Up PostgreSQL

Start PostgreSQL and open its SQL shell (`psql`) or another PostgreSQL tool.

The project database can be created by running:

```bat
psql -U postgres -f database_queries.sql
```

This SQL file:

- Creates the `library_db` database
- Creates the required tables
- Adds indexes
- Inserts sample authors, books, members, and borrowing records

If `library_db` already exists, remove or update it manually before running the script again.

## 5. Add Database Settings

Copy `example.env` and rename the copy to `.env`.

```bat
copy example.env .env
```

Open `.env` and replace the values with your PostgreSQL information:

```env
DB_HOST="localhost"
DB_PORT="5432"
DB_NAME="library_db"
DB_USER="postgres"
DB_PASS="your_postgres_password"
```

Important:

- `DB_NAME` must be `library_db`
- `DB_USER` must be a valid PostgreSQL user
- `DB_PASS` must be that user's password
- Never share or upload your real `.env` password

## 6. Run the Application

Run this command from the project folder:

```bat
python __main__.py
```

A menu will appear:

```text
1 : Find books by author name
2 : Find members who has overdue books
3 : Check top 3 most-borrowed books
4 : Find members who never borrowed
```

Enter a number and press Enter. The application will show the matching records. Press `Ctrl+C` to stop the program.

## Optional: Add Random Members

The project can add random member records from `randomuser.me`.

First, make sure PostgreSQL is running and the `.env` file is configured. Then run:

```bat
python seed.py
```

Enter how many users you need. This command requires an internet connection.

## Project Files

- `__main__.py` - Main menu and database queries
- `connect_database.py` - Loads `.env` settings and connects to PostgreSQL
- `database_queries.sql` - Database, tables, sample data, and borrow transaction
- `seed.py` - Adds random members
- `errors.py` - Custom error messages
- `example.env` - Example database settings
- `requirements.txt` - Python packages required by the project

## Common Problems

### Database connection error

Check that:

- PostgreSQL is running
- The database name is correct
- The username and password are correct
- `.env` is in the project folder

### Module not found

Activate the virtual environment and install the dependencies again:

```bat
pip install -r requirements.txt
```

### Database already exists

If `library_db` already exists, use PostgreSQL Admin or `psql` to remove or update the old database, then run the SQL setup file again.