import os

class Config:
    """Application configuration"""
    
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'flashfeed-super-secret-key-2024'
    
    # Database configuration
    DATABASE_NAME = 'flashfeed.db'
    
    # Application settings
    MAX_POST_LENGTH = 200
    POSTS_PER_PAGE = 50
    
    # Categories available for posts
    CATEGORIES = [
        'Lecture Halls',
        'Cafeteria',
        'Sports',
        'Wi-Fi',
        'Transportation',
        'Facilities',
        'Other'
    ]
    
    # User roles
    ROLE_ANONYMOUS = 'anonymous'
    ROLE_USER = 'user'
    ROLE_ADMIN = 'admin'
    
    # Report reasons
    REPORT_REASONS = [
        'Spam',
        'Inappropriate Content',
        'Harassment',
        'False Information',
        'Other'
    ]
    
    # Post status
    STATUS_ACTIVE = 'active'
    STATUS_REMOVED = 'removed'
    STATUS_RESOLVED = 'resolved'
    
    # Report status
    REPORT_STATUS_OPEN = 'open'
    REPORT_STATUS_DISMISSED = 'dismissed'
    REPORT_STATUS_RESOLVED = 'resolved'