from models.database import get_db
from config import Config
from datetime import datetime

class PostModel:
    """Handles all post-related database operations"""
    
    @staticmethod
    def create_post(user_id, username, content, category):
        """Create a new post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO posts (user_id, username, content, category, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, username, content, category, Config.STATUS_ACTIVE))
            
            post_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, "Post created successfully!", post_id
        except Exception as e:
            return False, f"Error creating post: {str(e)}", None
    
    @staticmethod
    def get_all_posts(status='active'):
        """Get all posts with specific status"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM posts 
            WHERE status = ?
            ORDER BY timestamp DESC
        ''', (status,))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def get_posts_by_category(category, status='active'):
        """Get posts filtered by category"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM posts 
            WHERE category = ? AND status = ?
            ORDER BY timestamp DESC
        ''', (category, status))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def get_most_upvoted(limit=50, status='active'):
        """Get posts sorted by upvote count"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM posts 
            WHERE status = ?
            ORDER BY upvote_count DESC, timestamp DESC
            LIMIT ?
        ''', (status, limit))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def get_post_by_id(post_id):
        """Get single post by ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM posts WHERE post_id = ?', (post_id,))
        post = cursor.fetchone()
        conn.close()
        
        return dict(post) if post else None
    
    @staticmethod
    def search_posts(query, status='active'):
        """Search posts by keyword"""
        conn = get_db()
        cursor = conn.cursor()
        
        search_term = f'%{query}%'
        cursor.execute('''
            SELECT * FROM posts 
            WHERE (content LIKE ? OR username LIKE ? OR category LIKE ?)
            AND status = ?
            ORDER BY timestamp DESC
        ''', (search_term, search_term, search_term, status))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def upvote_post(user_id, post_id):
        """Add upvote to post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Check if already upvoted
            cursor.execute('''
                SELECT * FROM upvotes 
                WHERE user_id = ? AND post_id = ?
            ''', (user_id, post_id))
            
            if cursor.fetchone():
                conn.close()
                return False, "You already upvoted this post"
            
            # Add upvote
            cursor.execute('''
                INSERT INTO upvotes (user_id, post_id)
                VALUES (?, ?)
            ''', (user_id, post_id))
            
            # Increment post upvote count
            cursor.execute('''
                UPDATE posts 
                SET upvote_count = upvote_count + 1 
                WHERE post_id = ?
            ''', (post_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Post upvoted!"
        except Exception as e:
            return False, f"Error upvoting: {str(e)}"
    
    @staticmethod
    def remove_upvote(user_id, post_id):
        """Remove upvote from post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM upvotes 
                WHERE user_id = ? AND post_id = ?
            ''', (user_id, post_id))
            
            if cursor.rowcount > 0:
                cursor.execute('''
                    UPDATE posts 
                    SET upvote_count = upvote_count - 1 
                    WHERE post_id = ?
                ''', (post_id,))
                
                conn.commit()
                conn.close()
                return True, "Upvote removed"
            
            conn.close()
            return False, "You haven't upvoted this post"
        except Exception as e:
            return False, f"Error removing upvote: {str(e)}"
    
    @staticmethod
    def check_upvoted(user_id, post_id):
        """Check if user has upvoted a post"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM upvotes 
            WHERE user_id = ? AND post_id = ?
        ''', (user_id, post_id))
        
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    @staticmethod
    def get_user_posts(user_id):
        """Get all posts by a specific user"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM posts 
            WHERE user_id = ?
            ORDER BY timestamp DESC
        ''', (user_id,))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def get_user_upvoted_posts(user_id):
        """Get all posts upvoted by user"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.* FROM posts p
            INNER JOIN upvotes u ON p.post_id = u.post_id
            WHERE u.user_id = ?
            ORDER BY u.timestamp DESC
        ''', (user_id,))
        
        posts = cursor.fetchall()
        conn.close()
        
        return [dict(post) for post in posts]
    
    @staticmethod
    def update_post_status(post_id, status):
        """Update post status (active/removed/resolved)"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE posts 
                SET status = ?
                WHERE post_id = ?
            ''', (status, post_id))
            
            conn.commit()
            conn.close()
            
            return True, f"Post status updated to {status}"
        except Exception as e:
            return False, f"Error updating status: {str(e)}"
    
    @staticmethod
    def delete_post(post_id):
        """Permanently delete a post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Delete associated upvotes
            cursor.execute('DELETE FROM upvotes WHERE post_id = ?', (post_id,))
            
            # Delete associated reports
            cursor.execute('DELETE FROM reports WHERE post_id = ?', (post_id,))
            
            # Delete associated responses
            cursor.execute('DELETE FROM responses WHERE post_id = ?', (post_id,))
            
            # Delete post
            cursor.execute('DELETE FROM posts WHERE post_id = ?', (post_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Post deleted successfully"
        except Exception as e:
            return False, f"Error deleting post: {str(e)}"
    
    @staticmethod
    def get_time_ago(timestamp):
        """Convert timestamp to relative time"""
        if isinstance(timestamp, str):
            try:
                timestamp = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
            except:
                return "Recently"
        
        now = datetime.now()
        diff = now - timestamp
        
        if diff.days > 0:
            return f"{diff.days}d ago"
        elif diff.seconds >= 3600:
            return f"{diff.seconds // 3600}h ago"
        elif diff.seconds >= 60:
            return f"{diff.seconds // 60}m ago"
        else:
            return "Just now"