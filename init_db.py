import sqlite3

def init_db():
    # Connect to SQLite database (it will create the file if it doesn't exist)
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Drop existing tables (if they exist) to avoid schema conflicts
    c.execute("DROP TABLE IF EXISTS users")
    c.execute("DROP TABLE IF EXISTS searched_emails")
    c.execute("DROP TABLE IF EXISTS classifications")

    # Create the 'users' table with 'name', 'username', 'email', and 'password'
    c.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT,        -- Added missing 'name' column
            username TEXT,
            email TEXT,
            password TEXT
        )
    ''')

    # Create the 'searched_emails' table for storing searched emails
    c.execute('''
        CREATE TABLE searched_emails (
            id INTEGER PRIMARY KEY,
            username TEXT,
            email TEXT,
            message TEXT
        )
    ''')

    # Create the 'classifications' table for storing email classification results
    c.execute('''
        CREATE TABLE classifications (
            id INTEGER PRIMARY KEY,
            username TEXT,
            email TEXT,
            message TEXT,
            result TEXT
        )
    ''')
    #     # Create the 'leaderboard' table for storing quiz scores
    # c.execute('''
    #     CREATE TABLE leaderboard (
    #         id INTEGER PRIMARY KEY AUTOINCREMENT,
    #         user_id INTEGER,
    #         username TEXT,
    #         score INTEGER,
    #         timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    #         FOREIGN KEY (user_id) REFERENCES users (id)
    #     )
    # ''')

    # Commit the changes and close the connection
    conn.commit()
    conn.close()

# Initialize the database when the application starts
init_db()
