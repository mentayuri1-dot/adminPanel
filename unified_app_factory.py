#!/usr/bin/env python3
"""
Unified Flask Application Factory
Production-ready Flask application with proper configuration and error handling
Supports both Reseller Bot and VIP Bot management
"""

import os
import sys
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
# Disable Flask-Limiter on Windows due to fcntl dependency
import platform
if platform.system() == 'Windows':
    LIMITER_AVAILABLE = False
    Limiter = None
    get_remote_address = None
else:
    try:
        from flask_limiter import Limiter
        from flask_limiter.util import get_remote_address
        LIMITER_AVAILABLE = True
    except ImportError:
        LIMITER_AVAILABLE = False
        Limiter = None
        get_remote_address = None
from werkzeug.middleware.proxy_fix import ProxyFix

# Add unified_utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'unified_utils'))

from unified_utils.database import UnifiedDatabase

def conditional_limiter(app, rate_limit):
    """Conditional rate limiter decorator"""
    def decorator(f):
        if hasattr(app, 'limiter') and app.limiter:
            return app.limiter.limit(rate_limit)(f)
        return f
    return decorator

def create_app(config_class=None):
    """Application factory function"""
    app = Flask(__name__)
    
    # Load configuration
    if config_class:
        app.config.from_object(config_class)
    else:
        # Default configuration
        app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
        app.config['LOG_LEVEL'] = os.getenv('LOG_LEVEL', 'INFO')
        app.config['LOG_FILE'] = os.getenv('LOG_FILE', 'logs/admin_panel.log')
    
    # Handle proxy headers (for reverse proxy setups)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
    
    # Initialize extensions
    init_extensions(app)
    
    # Initialize database
    init_database(app)
    
    # Register blueprints/routes
    register_routes(app)
    
    # Configure logging
    configure_logging(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app

def init_extensions(app):
    """Initialize Flask extensions"""
    # CORS
    CORS(app, origins=app.config.get('CORS_ORIGINS', ['*']))
    
    # Rate Limiting (only if available on platform)
    if LIMITER_AVAILABLE:
        limiter = Limiter(
            key_func=get_remote_address,
            default_limits=[app.config.get('RATELIMIT_DEFAULT', '100 per hour')],
            storage_uri=app.config.get('RATELIMIT_STORAGE_URL', 'memory://')
        )
        limiter.init_app(app)
        app.limiter = limiter
    else:
        app.limiter = None
        print("Warning: Rate limiting disabled - Flask-Limiter not available on this platform")

def init_database(app):
    """Initialize unified database connection"""
    try:
        app.db = UnifiedDatabase()
        # Test database connection
        reseller_users = app.db.get_user_count('reseller')
        vip_users = app.db.get_user_count('vip')
        app.logger.info(f"Unified database connected successfully")
        app.logger.info(f"Reseller bot users: {reseller_users}, VIP bot users: {vip_users}")
    except Exception as e:
        app.logger.error(f"Database connection failed: {e}")
        raise

def register_routes(app):
    """Register application routes"""
    
    @app.route('/')
    def index():
        """Main dashboard route"""
        try:
            # Get comprehensive statistics for both bots
            reseller_stats = {
                'total_users': app.db.get_user_count('reseller'),
                'total_orders': app.db.get_order_count('reseller'),
                'total_revenue': app.db.get_total_revenue('reseller'),
                'total_profit': app.db.get_total_profit('reseller'),
            }
            
            vip_stats = {
                'total_users': app.db.get_user_count('vip'),
                'total_orders': app.db.get_order_count('vip'),
                'total_revenue': app.db.get_total_revenue('vip'),
                'total_profit': app.db.get_total_profit('vip'),
            }
            
            # Combined stats
            combined_stats = {
                'total_users': reseller_stats['total_users'] + vip_stats['total_users'],
                'total_orders': reseller_stats['total_orders'] + vip_stats['total_orders'],
                'total_revenue': reseller_stats['total_revenue'] + vip_stats['total_revenue'],
                'total_profit': reseller_stats['total_profit'] + vip_stats['total_profit'],
                'reseller': reseller_stats,
                'vip': vip_stats
            }
            
            return render_template('dashboard.html', stats=combined_stats)
        except Exception as e:
            app.logger.error(f"Dashboard error: {e}")
            return render_template('error.html', error="Unable to load dashboard"), 500
    
    @app.route('/reseller')
    def reseller_dashboard():
        """Reseller bot specific dashboard"""
        try:
            stats = {
                'total_users': app.db.get_user_count('reseller'),
                'total_orders': app.db.get_order_count('reseller'),
                'total_revenue': app.db.get_total_revenue('reseller'),
                'total_profit': app.db.get_total_profit('reseller'),
                'pending_recharges': len(app.db.get_pending_recharge_requests('reseller')),
            }
            
            return render_template('dashboard.html', stats=stats, bot_type='reseller')
        except Exception as e:
            app.logger.error(f"Reseller dashboard error: {e}")
            return render_template('error.html', error="Unable to load reseller dashboard"), 500
    
    @app.route('/vip')
    def vip_dashboard():
        """VIP bot specific dashboard"""
        try:
            stats = {
                'total_users': app.db.get_user_count('vip'),
                'total_orders': app.db.get_order_count('vip'),
                'total_revenue': app.db.get_total_revenue('vip'),
                'total_profit': app.db.get_total_profit('vip'),
                'pending_recharges': len(app.db.get_pending_recharge_requests('vip')),
            }
            
            return render_template('dashboard.html', stats=stats, bot_type='vip')
        except Exception as e:
            app.logger.error(f"VIP dashboard error: {e}")
            return render_template('error.html', error="Unable to load VIP dashboard"), 500
    
    @app.route('/recharges')
    def recharges():
        """Recharges management route for both bots"""
        try:
            reseller_requests = app.db.get_pending_recharge_requests('reseller')
            vip_requests = app.db.get_pending_recharge_requests('vip')
            
            all_requests = []
            for req in reseller_requests:
                req['bot_type'] = 'reseller'
                all_requests.append(req)
            
            for req in vip_requests:
                req['bot_type'] = 'vip'
                all_requests.append(req)
            
            summary = {
                'total_pending': len(all_requests),
                'reseller_pending': len(reseller_requests),
                'vip_pending': len(vip_requests),
                'total_amount': sum(req.get('amount', 0) for req in all_requests)
            }
            
            return render_template('recharges.html', 
                                 requests=all_requests, 
                                 summary=summary)
        except Exception as e:
            app.logger.error(f"Recharges error: {e}")
            return render_template('error.html', error="Unable to load recharges"), 500
    
    @app.route('/users')
    def users():
        """Users management route for both bots"""
        try:
            reseller_users = app.db.get_all_users('reseller')
            vip_users = app.db.get_all_users('vip')
            
            enhanced_users = []
            
            # Process reseller users
            for user in reseller_users:
                user['bot_type'] = 'reseller'
                enhanced_users.append(user)
            
            # Process VIP users
            for user in vip_users:
                user['bot_type'] = 'vip'
                enhanced_users.append(user)
            
            stats = {
                'total_users': len(enhanced_users),
                'reseller_users': len(reseller_users),
                'vip_users': len(vip_users),
            }
            
            return render_template('users.html', users=enhanced_users, stats=stats)
        except Exception as e:
            app.logger.error(f"Users error: {e}")
            return render_template('error.html', error="Unable to load users"), 500
    
    @app.route('/orders')
    def orders():
        """Orders management route for both bots"""
        try:
            # Get order statistics for both bots
            reseller_orders = app.db.get_order_count('reseller')
            vip_orders = app.db.get_order_count('vip')
            
            order_stats = {
                'total_orders': reseller_orders + vip_orders,
                'reseller_orders': reseller_orders,
                'vip_orders': vip_orders,
                'reseller_revenue': app.db.get_total_revenue('reseller'),
                'vip_revenue': app.db.get_total_revenue('vip'),
            }
            
            return render_template('orders.html', **order_stats)
            
        except Exception as e:
            app.logger.error(f"Orders error: {e}")
            return render_template('error.html', error="Unable to load orders"), 500
    
    # Health check route
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    
    # API Routes
    @app.route('/api/users_list')
    def get_users_list():
        """API endpoint for users list with pagination"""
        try:
            page = int(request.args.get('page', 1))
            search = request.args.get('search', '')
            bot_type = request.args.get('bot_type', '')
            per_page = 10
            
            # Get users based on bot type
            if bot_type:
                all_users = app.db.get_all_users(bot_type)
            else:
                reseller_users = app.db.get_all_users('reseller')
                vip_users = app.db.get_all_users('vip')
                all_users = reseller_users + vip_users
            
            # Add bot_type to each user if not already present
            for user in all_users:
                if 'bot_type' not in user and bot_type:
                    user['bot_type'] = bot_type
            
            # Apply search filter
            if search:
                all_users = [u for u in all_users if 
                            search.lower() in str(u.get('username', '')).lower() or 
                            search.lower() in str(u.get('first_name', '')).lower() or
                            search.lower() in str(u.get('last_name', '')).lower() or
                            search.lower() in str(u.get('user_id', ''))]
            
            # Apply pagination
            total_users = len(all_users)
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            paginated_users = all_users[start_idx:end_idx]
            
            return jsonify({
                'status': 'success',
                'data': paginated_users,
                'current_page': page,
                'total_pages': (total_users + per_page - 1) // per_page,
                'total': total_users,
                'per_page': per_page
            })
        except Exception as e:
            app.logger.error(f"API users_list error: {e}")
            return jsonify({'status': 'error', 'message': 'Internal server error'}), 500
    
    @app.route('/api/orders_list')
    def get_orders_list():
        """API endpoint for orders list with pagination"""
        try:
            page = int(request.args.get('page', 1))
            bot_type = request.args.get('bot_type', '')
            per_page = 20
            
            # For now, we'll return a simplified response
            # In a full implementation, you would fetch actual orders from the database
            orders_list = []
            
            return jsonify({
                'status': 'success',
                'data': orders_list,
                'pagination': {
                    'current_page': page,
                    'total_pages': 1,
                    'total': 0,
                    'per_page': per_page
                }
            })
            
        except Exception as e:
            app.logger.error(f"API orders_list error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500

def configure_logging(app):
    """Configure application logging"""
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(app.config.get('LOG_FILE', 'logs/admin_panel.log'))
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        app.config.get('LOG_FILE', 'logs/admin_panel.log'),
        maxBytes=10485760,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
    app.logger.addHandler(file_handler)
    
    app.logger.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
    app.logger.info('Unified Admin Panel startup')

def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('error.html', error='Page not found'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Server Error: {error}')
        return render_template('error.html', error='Internal server error'), 500
    
    @app.errorhandler(429)
    def ratelimit_handler(e):
        return jsonify({'error': 'Rate limit exceeded', 'message': str(e.description)}), 429