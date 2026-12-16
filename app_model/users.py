import sqlite3

import bcrypt


# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    
    byte_password = password.encode("utf-8") #convert password into bytes 
    salt = bcrypt.gensalt() # generate random salt
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8")) # compare enterd password with stored hash password


# ---- SQL: create, read, update, delete -------------------------------------
def add_user(conn, username,password_hash,two_factor_secret,security_question,security_answer_hash,role="user"):
    "Insert a new user into the database"

    cur = conn.cursor()


    cur.execute("""
    INSERT INTO users (username,password_hash, role, two_factor_secret,two_factor_enabled,security_question,security_answer_hash)
    VALUES (?,?,?,?,1,?,?)""",
    (username, password_hash, role, two_factor_secret,security_question, security_answer_hash)
    ) # insert the new user informatuon into the users tabel

    conn.commit()




def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role,two_factor_secret,two_factor_enabled), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone() # return the user information


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall() # return all retrived records


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,)) # delete onlu the user matching ht specific username
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password, two_factor_secret,security_question, security_answer):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip() # remove whitespeces
    security_question=security_question.strip()
    security_answer=security_answer.strip().lower() #convert to lower case
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if security_question == "":
        return False , "Security question cannot be empty"

    if security_answer == "":
        return False , "Security answer cannot be empty"

    security_answer_hash = bcrypt.hashpw(
        security_answer.encode(),
        bcrypt.gensalt()
    ) # hash the security answer
    
    
    try:
        add_user(conn, username, generate_hash(password),two_factor_secret,security_question,security_answer_hash)
    except sqlite3.IntegrityError:   # handl e error if username already exists
        return False, "That username is already taken."
    return True, "Registered. You can log in now."



def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."      # same message for both problems


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists(): # checks whether the original users.txt file exists 
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1) #seperate the username and password hash using the comma
            if get_user(conn, name) is None: #checks whether username alreasy exists 
                add_user(conn, name, password_hash)
                added += 1
    return added


def get_security_question(conn,username):
    """Retrieve security question from database"""
    cur=conn.cursor()
    cur.execute("""
        SELECT security_question
        FROM users
        WHERE username = ?
    """,(username.strip(),)) #retrive the security question for the specific username


    result=cur.fetchone()

    if result:
        return result[0]

    return None


def verify_security_answer(conn,username,answer):
    """Verify answer entered with hashes answer"""
    cur=conn.cursor()

    cur.execute("""
        SELECT security_answer_hash FROM users WHERE username = ?""",(username.strip(),))

    result= cur.fetchone()

    if result is None or result[0]is None:
        return False # checks whether user exists ans has a stored security answer

    return bcrypt.checkpw(answer.strip().lower().encode(),result[0]) #compare the entered answer with a stored security answer



def reset_password(conn,username,new_password):
    """"If security asnwer is correct, password is allowed to be reset"""
    password_hash=generate_hash(new_password) #generate a new hash for the new password

    cur=conn.cursor()

    cur.execute("""
    UPDATE users SET password_hash = ? WHERE username = ?""",(password_hash,username))

    conn.commit()

