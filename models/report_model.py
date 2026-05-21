from models.database import get_db
from config import Config

class ReportModel:
    """Handles all report-related database operations"""
    
    @staticmethod
    def create_report(post_id, reporter_id, reason, details=""):
        """Create a new report for a post"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            # Check if user already reported this post
            cursor.execute('''
                SELECT * FROM reports 
                WHERE post_id = ? AND reporter_id = ?
            ''', (post_id, reporter_id))
            
            if cursor.fetchone():
                conn.close()
                return False, "You already reported this post"
            
            cursor.execute('''
                INSERT INTO reports (post_id, reporter_id, reason, details, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (post_id, reporter_id, reason, details, Config.REPORT_STATUS_OPEN))
            
            report_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, "Report submitted successfully!", report_id
        except Exception as e:
            return False, f"Error creating report: {str(e)}", None
    
    @staticmethod
    def get_all_reports(status='open'):
        """Get all reports with specific status"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, p.content, p.category, p.username as post_author
            FROM reports r
            INNER JOIN posts p ON r.post_id = p.post_id
            WHERE r.status = ?
            ORDER BY r.timestamp DESC
        ''', (status,))
        
        reports = cursor.fetchall()
        conn.close()
        
        return [dict(report) for report in reports]
    
    @staticmethod
    def get_report_by_id(report_id):
        """Get single report by ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.*, p.content, p.category, p.username as post_author
            FROM reports r
            INNER JOIN posts p ON r.post_id = p.post_id
            WHERE r.report_id = ?
        ''', (report_id,))
        
        report = cursor.fetchone()
        conn.close()
        
        return dict(report) if report else None
    
    @staticmethod
    def update_report_status(report_id, status):
        """Update report status (open/dismissed/resolved)"""
        try:
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE reports 
                SET status = ?
                WHERE report_id = ?
            ''', (status, report_id))
            
            conn.commit()
            conn.close()
            
            return True, f"Report status updated to {status}"
        except Exception as e:
            return False, f"Error updating report: {str(e)}"
    
    @staticmethod
    def dismiss_report(report_id):
        """Dismiss a report (mark as dismissed)"""
        return ReportModel.update_report_status(report_id, Config.REPORT_STATUS_DISMISSED)
    
    @staticmethod
    def resolve_report(report_id):
        """Resolve a report (mark as resolved)"""
        return ReportModel.update_report_status(report_id, Config.REPORT_STATUS_RESOLVED)
    
    @staticmethod
    def get_reports_count():
        """Get count of open reports"""
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as count FROM reports 
            WHERE status = ?
        ''', (Config.REPORT_STATUS_OPEN,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result['count'] if result else 0