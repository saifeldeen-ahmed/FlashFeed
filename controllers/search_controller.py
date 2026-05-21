from models.post_model import PostModel
from controllers.auth_controller import AuthController

class SearchController:
    """Handles search-related business logic"""
    
    @staticmethod
    def search(query, category='all'):
        """Search posts with optional category filter"""
        
        if not query or not query.strip():
            return []
        
        # Get search results
        posts = PostModel.search_posts(query.strip())
        
        # Filter by category if specified
        if category and category != 'all':
            posts = [post for post in posts if post['category'] == category]
        
        # Add time_ago and upvoted status
        user = AuthController.get_current_user()
        for post in posts:
            post['time_ago'] = PostModel.get_time_ago(post['timestamp'])
            
            if user:
                post['upvoted'] = PostModel.check_upvoted(user['user_id'], post['post_id'])
            else:
                post['upvoted'] = False
        
        return posts