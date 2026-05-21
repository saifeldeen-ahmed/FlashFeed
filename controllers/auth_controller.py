from flask import session
from models.user_model import UserModel
from config import Config

class AuthController:
    """Handles authentication logic"""
    
    @staticmethod
    def register(username, email, password, confirm_password):
        """Handle user registration"""
        
        # Validation
        if not all([username, email, password, confirm_password]):
            return False, "All fields are required"
        
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        if password != confirm_password:
            return False, "Passwords do not match"
        
        if '@' not in email or '.' not in email:
            return False, "Invalid email format"
        
        # Create user
        success, message, user_id = UserModel.create_user(username, email, password)
        
        if success:
            # Auto-login after registration
            user = UserModel.get_user_by_id(user_id)
            AuthController.set_session(user)
        
        return success, message
    
    @staticmethod
    def login(username, password):
        """Handle user login"""
        
        if not username or not password:
            return False, "Username and password are required"
        
        success, message, user = UserModel.authenticate(username, password)
        
        if success and user:
            AuthController.set_session(user)
        
        return success, message
    
    @staticmethod
    def logout():
        """Handle user logout"""
        session.clear()
        return True, "Logged out successfully"
    
    @staticmethod
    def set_session(user):
        """Set user session data"""
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['email'] = user['email']
        session['role'] = user['role']
    
    @staticmethod
    def get_current_user():
        """Get current logged-in user from session"""
        if 'user_id' in session:
            return {
                'user_id': session['user_id'],
                'username': session['username'],
                'email': session['email'],
                'role': session['role']
            }
        return None
    
    @staticmethod
    def is_authenticated():
        """Check if user is logged in"""
        return 'user_id' in session
    
    @staticmethod
    def is_admin():
        """Check if current user is admin"""
        return session.get('role') == Config.ROLE_ADMIN
    
    @staticmethod
    def require_login():
        """Check if user is logged in, return message if not"""
        if not AuthController.is_authenticated():
            return False, "Please login to access this feature"
        return True, None
    
    @staticmethod
    def require_admin():
        """Check if user is admin, return message if not"""
        if not AuthController.is_authenticated():
            return False, "Please login as admin"
        
        if not AuthController.is_admin():
            return False, "Admin access required"
        
        return True, None