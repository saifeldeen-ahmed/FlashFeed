from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import Config

from models.database import init_db
from models.response_model import ResponseModel
from controllers.auth_controller import AuthController
from controllers.post_controller import PostController
from controllers.admin_controller import AdminController
from controllers.search_controller import SearchController
from controllers.report_controller import ReportController

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
init_db()

# ==================== HELPER FUNCTIONS ====================

def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not AuthController.is_authenticated():
            flash('Please login to access this page', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin access"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not AuthController.is_authenticated():
            flash('Please login as admin', 'error')
            return redirect(url_for('login'))
        if not AuthController.is_admin():
            flash('Admin access required', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/')
def index():
    """Main feed page"""
    category = request.args.get('category', 'all')
    sort = request.args.get('sort', 'newest')
    
    posts = PostController.get_feed(category, sort)
    
    # Get admin responses for each post
    for post in posts:
        post['responses'] = ResponseModel.get_responses_by_post(post['post_id'])
    
    return render_template('index.html', 
                         posts=posts, 
                         current_category=category,
                         categories=Config.CATEGORIES,
                         user=AuthController.get_current_user())

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if AuthController.is_authenticated():
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        success, message = AuthController.register(username, email, password, confirm_password)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if AuthController.is_authenticated():
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        success, message = AuthController.login(username, password)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    success, message = AuthController.logout()
    flash(message, 'success')
    return redirect(url_for('index'))

# ==================== POST ROUTES ====================

@app.route('/post/new', methods=['GET', 'POST'])
@login_required
def create_post():
    """Create new post"""
    if request.method == 'POST':
        content = request.form.get('content')
        category = request.form.get('category')
        
        success, message = PostController.create_post(content, category)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('post_form.html', 
                         categories=Config.CATEGORIES,
                         user=AuthController.get_current_user())

@app.route('/post/<int:post_id>/upvote')
@login_required
def upvote_post(post_id):
    """Toggle upvote on post"""
    success, message = PostController.upvote_post(post_id)
    flash(message, 'success' if success else 'error')
    
    # Redirect back to the previous page
    return redirect(request.referrer or url_for('index'))

# ==================== REPORT ROUTES ====================

@app.route('/post/<int:post_id>/report', methods=['GET', 'POST'])
@login_required
def report_post(post_id):
    """Report a post"""
    if request.method == 'POST':
        reason = request.form.get('reason')
        details = request.form.get('details', '')
        
        success, message = ReportController.create_report(post_id, reason, details)
        
        if success:
            flash(message, 'success')
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('report_form.html', 
                         post_id=post_id,
                         reasons=Config.REPORT_REASONS,
                         user=AuthController.get_current_user())

# ==================== SEARCH ROUTES ====================

@app.route('/search')
def search():
    """Search posts"""
    query = request.args.get('q', '')
    category = request.args.get('category', 'all')
    
    if query:
        posts = SearchController.search(query, category)
    else:
        posts = []
    
    # Get admin responses for each post
    for post in posts:
        post['responses'] = ResponseModel.get_responses_by_post(post['post_id'])
    
    return render_template('search.html', 
                         posts=posts,
                         query=query,
                         category=category,
                         categories=Config.CATEGORIES,
                         user=AuthController.get_current_user())

# ==================== PROFILE ROUTES ====================

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    user = AuthController.get_current_user()
    user_posts, upvoted_posts = PostController.get_user_activity(user['user_id'])
    
    return render_template('profile.html',
                         user=user,
                         user_posts=user_posts,
                         upvoted_posts=upvoted_posts)

# ==================== ADMIN ROUTES ====================

@app.route('/admin')
@admin_required
def admin_panel():
    """Admin dashboard"""
    success, msg, stats = AdminController.get_dashboard_stats()
    
    return render_template('admin/admin_panel.html',
                         stats=stats,
                         user=AuthController.get_current_user())

@app.route('/admin/reports')
@admin_required
def admin_reports():
    """View all reports"""
    status = request.args.get('status', 'open')
    success, msg, reports = AdminController.get_reports(status)
    
    return render_template('admin/reports.html',
                         reports=reports,
                         current_status=status,
                         user=AuthController.get_current_user())

@app.route('/admin/report/<int:report_id>/dismiss', methods=['POST'])
@admin_required
def dismiss_report(report_id):
    """Dismiss a report"""
    success, message = AdminController.dismiss_report(report_id)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_reports'))

@app.route('/admin/report/<int:report_id>/remove', methods=['POST'])
@admin_required
def remove_reported_post(report_id):
    """Remove post associated with report"""
    success, message = AdminController.remove_reported_post(report_id)
    flash(message, 'success' if success else 'error')
    return redirect(url_for('admin_reports'))

@app.route('/admin/post/<int:post_id>/respond', methods=['POST'])
@admin_required
def respond_to_post(post_id):
    """Admin responds to a post"""
    content = request.form.get('content')
    
    success, message = AdminController.respond_to_post(post_id, content)
    flash(message, 'success' if success else 'error')
    
    return redirect(request.referrer or url_for('index'))

@app.route('/admin/post/<int:post_id>/resolve', methods=['POST'])
@admin_required
def mark_resolved(post_id):
    """Mark post as resolved"""
    success, message = AdminController.mark_post_resolved(post_id)
    flash(message, 'success' if success else 'error')
    
    return redirect(request.referrer or url_for('index'))

@app.route('/admin/post/<int:post_id>/activate', methods=['POST'])
@admin_required
def mark_active(post_id):
    """Mark post as active"""
    success, message = AdminController.mark_post_active(post_id)
    flash(message, 'success' if success else 'error')
    
    return redirect(request.referrer or url_for('admin_reports'))

@app.route('/admin/users')
@admin_required
def admin_users():
    """View all users"""
    success, msg, users = AdminController.get_all_users()
    
    return render_template('admin/users.html',
                         users=users,
                         user=AuthController.get_current_user())

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

# ==================== RUN APP ====================

if __name__ == '__main__':
    app.run(debug=True, port=5000)