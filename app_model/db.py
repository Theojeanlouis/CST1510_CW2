import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db" #location of the sqlite databse


def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    path.parent.mkdir(parents= True, exist_ok=True) #create DATA folder if it does not already exists
    return sqlite3.connect(path) #connect database and return connection