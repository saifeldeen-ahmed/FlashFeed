import sqlite3
from config import Config
from werkzeug.security import generate_password_hash

def get_db():
    """Create and return database connection"""
    conn = sqlite3.connect(Config.DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with all required tables"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Posts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'active',
            upvote_count INTEGER DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Upvotes table (prevents duplicate upvotes)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS upvotes (
            upvote_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            post_id INTEGER NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, post_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (post_id) REFERENCES posts(post_id)
        )
    ''')
    
    # Reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            reporter_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            details TEXT,
            status TEXT DEFAULT 'open',
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(post_id),
            FOREIGN KEY (reporter_id) REFERENCES users(user_id)
        )
    ''')
    
    # Admin responses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS responses (
            response_id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            admin_id INTEGER NOT NULL,
            admin_username TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(post_id),
            FOREIGN KEY (admin_id) REFERENCES users(user_id)
        )
    ''')
    
    # Check if admin exists, if not create one
    cursor.execute("SELECT * FROM users WHERE role='admin'")
    if not cursor.fetchone():
        admin_password = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
        ''', ('admin', 'admin@flashfeed.com', admin_password, 'admin'))
        print("✓ Default admin created: username='admin', password='admin123'")
    
    # Add sample posts if database is empty
    cursor.execute("SELECT COUNT(*) FROM posts")
    if cursor.fetchone()[0] == 0:
        sample_posts = [
            (None, 'Anonymous', 'The Wi-Fi in the library keeps disconnecting during exams!', 'Wi-Fi', 'active', 15),
            (None, 'Student123', 'Cafeteria needs more vegetarian options.', 'Cafeteria', 'active', 8),
            (None, 'CampusUser', 'Air conditioning in Lecture Hall A is too cold.', 'Lecture Halls', 'active', 12),
            (None, 'Athlete', 'Gym equipment needs maintenance and upgrades.', 'Sports', 'active', 5),
        ]
        cursor.executemany('''
            INSERT INTO posts (user_id, username, content, category, status, upvote_count)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_posts)
        print("✓ Sample posts added")
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully")

if __name__ == '__main__':
    init_db()