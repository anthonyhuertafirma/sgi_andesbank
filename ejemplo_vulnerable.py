# Ejemplo de código con posibles vulnerabilidades
import sqlite3

def login(username, password):
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute(query)  # Posible SQL injection
    return cursor.fetchone()

def get_user_data(user_id):
    import os
    os.system(f"echo {user_id}")  # Posible command injection
    eval("print('hello')")  # Uso de eval
