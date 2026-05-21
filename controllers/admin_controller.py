from models.report_model import ReportModel
from models.post_model import PostModel
from models.response_model import ResponseModel
from models.user_model import UserModel
from controllers.auth_controller import AuthController
from config import Config

class AdminController:
    """Handles admin-related business logic"""
    
    @staticmethod
    def get_reports(status='open'):
        """Get all reports"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg, []
        
        reports = ReportModel.get_all_reports(status)
        
        # Add time_ago for each report
        for report in reports:
            report['time_ago'] = PostModel.get_time_ago(report['timestamp'])
        
        return True, None, reports
    
    @staticmethod
    def dismiss_report(report_id):
        """Dismiss a report (post is fine)"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        success, message = ReportModel.dismiss_report(report_id)
        return success, message
    
    @staticmethod
    def remove_reported_post(report_id):
        """Remove the post associated with a report"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        # Get report details
        report = ReportModel.get_report_by_id(report_id)
        if not report:
            return False, "Report not found"
        
        post_id = report['post_id']
        
        # Remove the post (set status to removed)
        success, message = PostModel.update_post_status(post_id, Config.STATUS_REMOVED)
        
        if success:
            # Mark report as resolved
            ReportModel.resolve_report(report_id)
        
        return success, message
    
    @staticmethod
    def respond_to_post(post_id, content):
        """Admin responds to a post"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        # Validation
        if not content or not content.strip():
            return False, "Response content cannot be empty"
        
        if len(content) > 500:
            return False, "Response must be 500 characters or less"
        
        # Get admin user
        admin = AuthController.get_current_user()
        
        # Create response
        success, message, response_id = ResponseModel.create_response(
            post_id,
            admin['user_id'],
            admin['username'],
            content.strip()
        )
        
        return success, message
    
    @staticmethod
    def mark_post_resolved(post_id):
        """Mark a post as resolved"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        success, message = PostModel.update_post_status(post_id, Config.STATUS_RESOLVED)
        return success, message
    
    @staticmethod
    def mark_post_active(post_id):
        """Mark a post as active (restore)"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        success, message = PostModel.update_post_status(post_id, Config.STATUS_ACTIVE)
        return success, message
    
    @staticmethod
    def delete_post_permanently(post_id):
        """Permanently delete a post"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg
        
        success, message = PostModel.delete_post(post_id)
        return success, message
    
    @staticmethod
    def get_all_users():
        """Get all users"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg, []
        
        users = UserModel.get_all_users()
        return True, None, users
    
    @staticmethod
    def get_dashboard_stats():
        """Get statistics for admin dashboard"""
        
        # Check admin access
        is_admin, msg = AuthController.require_admin()
        if not is_admin:
            return False, msg, {}
        
        stats = {
            'open_reports': ReportModel.get_reports_count(),
            'total_posts': len(PostModel.get_all_posts()),
            'total_users': len(UserModel.get_all_users())
        }
        
        return True, None, stats