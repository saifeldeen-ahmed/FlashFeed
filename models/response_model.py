from models.database import get_db

class ResponseModel:
    """Handles all admin response-related database operations"""
    
    @staticmethod
    def create_response(post_id, admin_id, admin_username, content):
        """Create an admin response to a post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO responses (post_id, admin_id, admin_username, content)
                VALUES (?, ?, ?, ?)
            ''', (post_id, admin_id, admin_username, content))
            
            response_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, "Response posted successfully!", response_id
        except Exception as e:
            return False, f"Error creating response: {str(e)}", None
    
    @staticmethod
    def get_responses_by_post(post_id):
        """Get all admin responses for a specific post"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM responses 
            WHERE post_id = ?
            ORDER BY timestamp ASC
        ''', (post_id,))
        
        responses = cursor.fetchall()
        conn.close()
        
        return [dict(response) for response in responses]
    
    @staticmethod
    def get_all_responses():
        """Get all admin responses"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, p.content as post_content, p.username as post_author
            FROM responses r
            INNER JOIN posts p ON r.post_id = p.post_id
            ORDER BY r.timestamp DESC
        ''')
        
        responses = cursor.fetchall()
        conn.close()
        
        return [dict(response) for response in responses]
    
    @staticmethod
    def delete_response(response_id):
        """Delete an admin response"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM responses WHERE response_id = ?', (response_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Response deleted successfully"
        except Exception as e:
            return False, f"Error deleting response: {str(e)}"