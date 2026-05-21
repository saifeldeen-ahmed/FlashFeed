from models.post_model import PostModel
from controllers.auth_controller import AuthController
from config import Config

class PostController:
    """Handles post-related business logic"""
    
    @staticmethod
    def create_post(content, category):
        """Create a new post"""
        
        # Check authentication
        is_auth, msg = AuthController.require_login()
        if not is_auth:
            return False, msg
        
        # Validation
        if not content or not content.strip():
            return False, "Post content cannot be empty"
        
        if len(content) > Config.MAX_POST_LENGTH:
            return False, f"Post content must be {Config.MAX_POST_LENGTH} characters or less"
        
        if category and category not in Config.CATEGORIES:
            return False, "Invalid category selected"
        
        # Get current user
        user = AuthController.get_current_user()
        
        # Create post
        success, message, post_id = PostModel.create_post(
            user['user_id'],
            user['username'],
            content.strip(),
            category or 'Other'
        )
        
        return success, message
    
    @staticmethod
    def get_feed(category='all', sort='newest'):
        """Get posts for the feed"""
        
        if category == 'all':
            if sort == 'most_upvoted':
                posts = PostModel.get_most_upvoted()
            else:
                posts = PostModel.get_all_posts()
        elif category in Config.CATEGORIES:
            posts = PostModel.get_posts_by_category(category)
        else:
            posts = PostModel.get_all_posts()
        
        # Add time_ago and upvoted status for each post
        user = AuthController.get_current_user()
        for post in posts:
            post['time_ago'] = PostModel.get_time_ago(post['timestamp'])
            
            if user:
                post['upvoted'] = PostModel.check_upvoted(user['user_id'], post['post_id'])
            else:
                post['upvoted'] = False
        
        return posts
    
    @staticmethod
    def upvote_post(post_id):
        """Toggle upvote on a post"""
        
        # Check authentication
        is_auth, msg = AuthController.require_login()
        if not is_auth:
            return False, msg
        
        user = AuthController.get_current_user()
        
        # Check if already upvoted
        if PostModel.check_upvoted(user['user_id'], post_id):
            # Remove upvote
            success, message = PostModel.remove_upvote(user['user_id'], post_id)
        else:
            # Add upvote
            success, message = PostModel.upvote_post(user['user_id'], post_id)
        
        return success, message
    
    @staticmethod
    def get_user_activity(user_id):
        """Get user's posts and upvoted posts"""
        
        user_posts = PostModel.get_user_posts(user_id)
        upvoted_posts = PostModel.get_user_upvoted_posts(user_id)
        
        # Add time_ago
        for post in user_posts:
            post['time_ago'] = PostModel.get_time_ago(post['timestamp'])
        
        for post in upvoted_posts:
            post['time_ago'] = PostModel.get_time_ago(post['timestamp'])
        
        return user_posts, upvoted_posts
    
    @staticmethod
    def search_posts(query):
        """Search posts by keyword"""
        
        if not query or not query.strip():
            return []
        
        posts = PostModel.search_posts(query.strip())
        
        # Add time_ago and upvoted status
        user = AuthController.get_current_user()
        for post in posts:
            post['time_ago'] = PostModel.get_time_ago(post['timestamp'])
            
            if user:
                post['upvoted'] = PostModel.check_upvoted(user['user_id'], post['post_id'])
            else:
                post['upvoted'] = False
        
        return posts