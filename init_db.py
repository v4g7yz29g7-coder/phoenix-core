import sqlite3
conn = sqlite3.connect('phoenix.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS sparks
             (id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id TEXT,
              knowledge_id TEXT,
              value INTEGER,
              created_at TIMESTAMP)''')
c.execute('''CREATE TABLE IF NOT EXISTS users
             (id TEXT PRIMARY KEY,
              did TEXT,
              username TEXT,
              created_at TIMESTAMP)''')
c.execute('''CREATE TABLE IF NOT EXISTS profiles
             (user_id TEXT PRIMARY KEY,
              bio TEXT,
              avatar TEXT,
              public_blog INTEGER DEFAULT 0)''')
conn.commit()
conn.close()
print('✅ База данных инициализирована')
