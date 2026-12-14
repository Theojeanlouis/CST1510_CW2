def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            two_factor_secret TEXT,
            two_factor_enabled INTEGER DEFAULT 0,
            security_question TEXT,
            security_answer_hash TEXT
        )
    """)
    cur.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cur.fetchall()]

    if "two_factor_secret" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN two_factor_secret TEXT")

    if "two_factor_enabled" not in columns:
        cur.execute("""
            ALTER TABLE users
            ADD COLUMN two_factor_enabled INTEGER DEFAULT 0
        """)


    if "security_question" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN security_question TEXT")


    if "security_answer_hash" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN security_answer_hash TEXT ")
    conn.commit()
    


