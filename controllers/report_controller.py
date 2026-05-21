from models.report_model import ReportModel
from controllers.auth_controller import AuthController
from config import Config

class ReportController:
    """Handles report-related business logic"""
    
    @staticmethod
    def create_report(post_id, reason, details=""):
        """Create a report for a post"""
        
        # Check authentication
        is_auth, msg = AuthController.require_login()
        if not is_auth:
            return False, msg
        
        # Validation
        if not reason or reason not in Config.REPORT_REASONS:
            return False, "Please select a valid reason"
        
        if len(details) > 500:
            return False, "Details must be 500 characters or less"
        
        # Get current user
        user = AuthController.get_current_user()
        
        # Create report
        success, message, report_id = ReportModel.create_report(
            post_id,
            user['user_id'],
            reason,
            details.strip() if details else ""
        )
        
        return success, message