from models.database import get_db
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

class UserModel:
    """Handles all user-related database operations"""
    
    @staticmethod
    def create_user(username, email, password, role='user'):
        """Create a new user account"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Hash the password
            hashed_password = generate_password_hash(password)
            
            cursor.execute('''
                INSERT INTO users (username, email, password, role)
                VALUES (?, ?, ?, ?)
            ''', (username, email, hashed_password, role))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, "Account created successfully!", user_id
        except sqlite3.IntegrityError:
            return False, "Username or email already exists", None
        except Exception as e:
            return False, f"Error creating account: {str(e)}", None
    
    @staticmethod
    def authenticate(username, password):
        """Verify user credentials"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            return True, "Login successful!", dict(user)
        
        return False, "Invalid username or password", None
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    @staticmethod
    def get_user_by_username(username):
        """Get user by username"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    @staticmethod
    def is_admin(user_id):
        """Check if user is admin"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT role FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result and result['role'] == 'admin'
    
    @staticmethod
    def get_all_users():
        """Get all users (admin only)"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT user_id, username, email, role, created_at FROM users ORDER BY created_at DESC')
        users = cursor.fetchall()
        conn.close()
        
        return [dict(user) for user in users]