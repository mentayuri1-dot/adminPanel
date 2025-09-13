#!/usr/bin/env python3
"""
Flask Application Factory
Production-ready Flask application with proper configuration and error handling
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template, request, jsonify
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

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
# Add unified_utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'unified_utils'))

# Import Supabase integration
try:
    from supabase_admin_db import supabase_admin_db
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    supabase_admin_db = None

from utils.database import Database
from utils.balance import BalanceManager
# Import unified database as fallback
try:
    from unified_utils.database import UnifiedDatabase
    UNIFIED_DB_AVAILABLE = True
except ImportError:
    UNIFIED_DB_AVAILABLE = False
    UnifiedDatabase = None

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
        from production_config import get_config
        app.config.from_object(get_config())
    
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
    """Initialize database connection"""
    db_path = app.config.get('DATABASE_PATH')
    
    # Try to use unified database if available
    if UNIFIED_DB_AVAILABLE and os.getenv('USE_UNIFIED_DB', 'false').lower() == 'true':
        try:
            app.db = UnifiedDatabase()
            app.logger.info("Using unified database")
        except Exception as e:
            app.logger.warning(f"Failed to initialize unified database: {e}")
            app.db = Database(db_path)
            app.balance_manager = BalanceManager(app.db)
    # Try to use Supabase if available
    elif SUPABASE_AVAILABLE and os.getenv('USE_SUPABASE', 'false').lower() == 'true':
        try:
            app.db = supabase_admin_db
            app.logger.info("Using Supabase database")
        except Exception as e:
            app.logger.warning(f"Failed to initialize Supabase database: {e}")
            app.db = Database(db_path)
            app.balance_manager = BalanceManager(app.db)
    else:
        app.db = Database(db_path)
        app.balance_manager = BalanceManager(app.db)
    
    # Test database connection
    try:
        app.db.get_user_count()
        app.logger.info(f"Database connected successfully: {db_path}")
    except Exception as e:
        app.logger.error(f"Database connection failed: {e}")
        raise

def register_routes(app):
    """Register application routes"""
    
    @app.route('/')
    def dashboard():
        """Dashboard route"""
        try:
            # Get comprehensive statistics from database
            stats = {
                'total_users': app.db.get_user_count(),
                'total_orders': app.db.get_order_count(),
                'pending_recharges': len(app.db.get_pending_recharge_requests()) if hasattr(app.db, 'get_pending_recharge_requests') else 0,
                'total_revenue': app.db.get_total_revenue(),
                'total_profit': app.db.get_total_profit(),
                'today_revenue': app.db.get_revenue_last_days(1),
                'today_profit': app.db.get_profit_last_days(1),
                'week_revenue': app.db.get_revenue_last_days(7),
                'week_profit': app.db.get_profit_last_days(7),
                'month_revenue': app.db.get_revenue_last_days(30),
                'month_profit': app.db.get_profit_last_days(30),
                'today_users': app.db.get_new_users_count(1) if hasattr(app.db, 'get_new_users_count') else 0,
                'week_users': app.db.get_new_users_count(7) if hasattr(app.db, 'get_new_users_count') else 0,
                'month_users': app.db.get_new_users_count(30) if hasattr(app.db, 'get_new_users_count') else 0,
                'today_orders': app.db.get_orders_count_last_days(1) if hasattr(app.db, 'get_orders_count_last_days') else 0,
                'week_orders': app.db.get_orders_count_last_days(7) if hasattr(app.db, 'get_orders_count_last_days') else 0,
                'month_orders': app.db.get_orders_count_last_days(30) if hasattr(app.db, 'get_orders_count_last_days') else 0
            }
            
            # Calculate profit margins
            stats['profit_margin_total'] = (stats['total_profit'] / stats['total_revenue'] * 100) if stats['total_revenue'] > 0 else 0
            stats['profit_margin_today'] = (stats['today_profit'] / stats['today_revenue'] * 100) if stats['today_revenue'] > 0 else 0
            stats['profit_margin_week'] = (stats['week_profit'] / stats['week_revenue'] * 100) if stats['week_revenue'] > 0 else 0
            stats['profit_margin_month'] = (stats['month_profit'] / stats['month_revenue'] * 100) if stats['month_revenue'] > 0 else 0
            
            # Average order value
            stats['avg_order_value'] = (stats['total_revenue'] / stats['total_orders']) if stats['total_orders'] > 0 else 0
            
            return render_template('dashboard.html', stats=stats)
        except Exception as e:
            app.logger.error(f"Dashboard error: {e}")
            return render_template('error.html', error="Unable to load dashboard"), 500
    
    @app.route('/supabase-dashboard')
    def supabase_dashboard():
        """Supabase dashboard route"""
        if not SUPABASE_AVAILABLE:
            return render_template('error.html', error="Supabase integration not available"), 500
            
        try:
            # Get comprehensive statistics from Supabase
            stats = {
                'total_users': app.db.get_user_count() if hasattr(app.db, 'get_user_count') else 0,
                'total_orders': app.db.get_order_count() if hasattr(app.db, 'get_order_count') else 0,
                'pending_recharges': len(app.db.get_pending_recharge_requests()) if hasattr(app.db, 'get_pending_recharge_requests') else 0,
                'total_revenue': app.db.get_total_revenue() if hasattr(app.db, 'get_total_revenue') else 0,
                'total_profit': app.db.get_total_profit() if hasattr(app.db, 'get_total_profit') else 0,
                'today_revenue': app.db.get_revenue_last_days(1) if hasattr(app.db, 'get_revenue_last_days') else 0,
                'today_profit': app.db.get_profit_last_days(1) if hasattr(app.db, 'get_profit_last_days') else 0,
                'week_revenue': app.db.get_revenue_last_days(7) if hasattr(app.db, 'get_revenue_last_days') else 0,
                'week_profit': app.db.get_profit_last_days(7) if hasattr(app.db, 'get_profit_last_days') else 0,
                'month_revenue': app.db.get_revenue_last_days(30) if hasattr(app.db, 'get_revenue_last_days') else 0,
                'month_profit': app.db.get_profit_last_days(30) if hasattr(app.db, 'get_profit_last_days') else 0,
                'today_users': app.db.get_new_users_count(1) if hasattr(app.db, 'get_new_users_count') else 0,
                'week_users': app.db.get_new_users_count(7) if hasattr(app.db, 'get_new_users_count') else 0,
                'month_users': app.db.get_new_users_count(30) if hasattr(app.db, 'get_new_users_count') else 0,
                'today_orders': app.db.get_orders_count_last_days(1) if hasattr(app.db, 'get_orders_count_last_days') else 0,
                'week_orders': app.db.get_orders_count_last_days(7) if hasattr(app.db, 'get_orders_count_last_days') else 0,
                'month_orders': app.db.get_orders_count_last_days(30) if hasattr(app.db, 'get_orders_count_last_days') else 0
            }
            
            # Calculate profit margins
            stats['profit_margin_total'] = (stats['total_profit'] / stats['total_revenue'] * 100) if stats['total_revenue'] > 0 else 0
            stats['profit_margin_today'] = (stats['today_profit'] / stats['today_revenue'] * 100) if stats['today_revenue'] > 0 else 0
            stats['profit_margin_week'] = (stats['week_profit'] / stats['week_revenue'] * 100) if stats['week_revenue'] > 0 else 0
            stats['profit_margin_month'] = (stats['month_profit'] / stats['month_revenue'] * 100) if stats['month_revenue'] > 0 else 0
            
            # Average order value
            stats['avg_order_value'] = (stats['total_revenue'] / stats['total_orders']) if stats['total_orders'] > 0 else 0
            
            return render_template('dashboard.html', stats=stats, source="Supabase")
        except Exception as e:
            app.logger.error(f"Supabase Dashboard error: {e}")
            return render_template('error.html', error="Unable to load Supabase dashboard"), 500
    
    @app.route('/recharges')
    def recharges():
        """Recharges management route"""
        try:
            if hasattr(app.db, 'get_pending_recharge_requests'):
                pending_requests = app.db.get_pending_recharge_requests()
            else:
                pending_requests = app.balance_manager.get_pending_recharge_requests()
            
            summary = {
                'total_pending': len(pending_requests),
                'total_amount': sum(req.get('amount', 0) for req in pending_requests)
            }
            
            return render_template('recharges.html', 
                                 requests=pending_requests, 
                                 summary=summary)
        except Exception as e:
            app.logger.error(f"Recharges error: {e}")
            return render_template('error.html', error="Unable to load recharges"), 500
    
    @app.route('/users')
    def users():
        """Users management route"""
        try:
            if hasattr(app.db, 'get_all_users'):
                all_users = app.db.get_all_users()
            else:
                all_users = app.db.get_all_users()
            
            enhanced_users = []
            for user in all_users:
                if hasattr(app.db, 'search_user_by_id'):
                    user_data = app.db.search_user_by_id(user['user_id']) if isinstance(user, dict) and 'user_id' in user else user
                else:
                    user_data = app.db.search_user_by_id(user['user_id'])
                if user_data:
                    enhanced_users.append({
                        'id': user_data['user_id'],
                        'username': user_data['username'] or 'N/A',
                        'first_name': user_data['first_name'] or '',
                        'last_name': user_data['last_name'] or '',
                        'balance': user_data['balance'] or 0.0,
                        'total_orders': user_data['total_orders'] or 0,
                        'total_spent': user_data['total_spent'] or 0.0,
                        'join_date': user_data['join_date'],
                        'status': 'active'
                    })
            
            stats = {
                'total_users': len(enhanced_users),
                'active_users': len([u for u in enhanced_users if u['status'] == 'active']),
                'total_balance': sum(u['balance'] for u in enhanced_users)
            }
            
            return render_template('users.html', users=enhanced_users, stats=stats)
        except Exception as e:
            app.logger.error(f"Users error: {e}")
            return render_template('error.html', error="Unable to load users"), 500
    
    @app.route('/orders')
    def orders():
        """Orders management route"""
        try:
            # Get order statistics for the orders page
            total_orders = app.db.get_order_count()
            
            # Get orders by status using the new method
            status_counts = app.db.get_orders_count_by_status()
            pending_orders = status_counts.get('pending', 0)
            completed_orders = status_counts.get('completed', 0)
            
            # Get revenue and profit
            total_revenue = app.db.get_total_revenue()
            total_profit = app.db.get_total_profit()
            
            order_stats = {
                'total_orders': total_orders,
                'pending_orders': pending_orders,
                'completed_orders': completed_orders,
                'total_revenue': total_revenue,
                'total_profit': total_profit
            }
            
            return render_template('orders.html', **order_stats)
            
        except Exception as e:
            app.logger.error(f"Orders error: {e}")
            return render_template('error.html', error="Unable to load orders"), 500
    
    @app.route('/edit-history')
    def edit_history():
        """Edit history route - displays admin balance change logs"""
        try:
            page = int(request.args.get('page', 1))
            per_page = 20
            offset = (page - 1) * per_page
            
            # Get admin balance logs
            logs = app.db.get_admin_balance_logs(limit=per_page, offset=offset)
            total_logs = app.db.get_admin_logs_count()
            
            # Calculate pagination info
            total_pages = (total_logs + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            return render_template('edit_history.html', 
                                 logs=logs,
                                 page=page,
                                 total_pages=total_pages,
                                 has_prev=has_prev,
                                 has_next=has_next,
                                 total_logs=total_logs)
            
        except Exception as e:
            app.logger.error(f"Edit history error: {e}")
            return render_template('error.html', error="Unable to load edit history"), 500
    
    # API Routes
    register_api_routes(app)

def register_api_routes(app):
    """Register API routes with rate limiting"""
    
    @app.route('/api/users_list')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_users_list():
        """API endpoint for users list with pagination"""
        try:
            page = int(request.args.get('page', 1))
            search = request.args.get('search', '')
            sort_by = request.args.get('sort_by', 'user_id')
            sort_order = request.args.get('sort_order', 'asc')
            per_page = 10
            
            all_users = app.db.get_all_users()
            
            enhanced_users = []
            for user in all_users:
                user_data = app.db.search_user_by_id(user['user_id'])
                if user_data:
                    enhanced_users.append({
                        'id': user_data['user_id'],
                        'username': user_data['username'] or 'N/A',
                        'first_name': user_data['first_name'] or '',
                        'last_name': user_data['last_name'] or '',
                        'balance': user_data['balance'] or 0.0,
                        'total_orders': user_data['total_orders'] or 0,
                        'total_spent': user_data['total_spent'] or 0.0,
                        'join_date': user_data['join_date'],
                        'status': 'active'
                    })
            
            # Apply search filter
            if search:
                enhanced_users = [u for u in enhanced_users if 
                                search.lower() in str(u['username']).lower() or 
                                search.lower() in str(u['first_name']).lower() or
                                search.lower() in str(u['last_name']).lower() or
                                search.lower() in str(u['id'])]
            
            # Apply sorting
            reverse = sort_order == 'desc'
            if sort_by in ['id', 'balance', 'total_orders', 'total_spent']:
                enhanced_users.sort(key=lambda x: x[sort_by], reverse=reverse)
            else:
                enhanced_users.sort(key=lambda x: str(x.get(sort_by, '')), reverse=reverse)
            
            # Apply pagination
            total_users = len(enhanced_users)
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            paginated_users = enhanced_users[start_idx:end_idx]
            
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
    
    @app.route('/api/recharge/<int:request_id>/<action>', methods=['POST'])
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def handle_recharge(request_id, action):
        """Handle recharge approval/rejection"""
        try:
            # For now, using a default admin_id of 1. In a real implementation,
            # you would get this from the authenticated admin session
            admin_id = 1
            
            if action == 'approve':
                success = app.balance_manager.approve_recharge_request(request_id, admin_id)
                message = 'Recharge approved successfully' if success else 'Failed to approve recharge'
            elif action == 'reject':
                success = app.balance_manager.reject_recharge_request(request_id, admin_id)
                message = 'Recharge rejected successfully' if success else 'Failed to reject recharge'
            else:
                return jsonify({'status': 'error', 'message': 'Invalid action'}), 400
            
            # Return the correct format expected by the frontend
            status = 'success' if success else 'error'
            return jsonify({'status': status, 'message': message})
        except Exception as e:
            app.logger.error(f"API recharge action error: {e}")
            return jsonify({'status': 'error', 'message': 'Internal server error'}), 500
    
    @app.route('/api/orders_list')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_orders_list():
        """API endpoint for orders list with advanced filtering and pagination"""
        try:
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 20))
            search = request.args.get('search', '')
            status = request.args.get('status', '')
            date_from = request.args.get('date_from', '')
            date_to = request.args.get('date_to', '')
            sort_by = request.args.get('sort_by', 'order_id')
            sort_order = request.args.get('sort_order', 'desc')
            
            # Use the new database method
            result = app.db.get_orders_with_filters(
                search=search if search else None,
                status=status if status else None,
                date_from=date_from if date_from else None,
                date_to=date_to if date_to else None,
                sort_by=sort_by,
                sort_order=sort_order,
                page=page,
                per_page=per_page
            )
            
            # Format data for frontend
            orders_list = []
            for order in result['orders']:
                order_dict = dict(order)
                order_dict['username'] = order_dict['username'] or 'N/A'
                order_dict['full_name'] = f"{order_dict['first_name'] or ''} {order_dict['last_name'] or ''}".strip() or 'N/A'
                order_dict['profit'] = float(order_dict['profit'] or 0)
                order_dict['price'] = float(order_dict['price'] or 0)
                order_dict['cost'] = float(order_dict['cost'] or 0)
                orders_list.append(order_dict)
            
            return jsonify({
                'status': 'success',
                'data': orders_list,
                'pagination': {
                    'current_page': result['page'],
                    'total_pages': result['total_pages'],
                    'total': result['total'],
                    'per_page': result['per_page']
                }
            })
            
        except Exception as e:
            app.logger.error(f"API orders_list error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500
    
    @app.route('/api/orders/<order_id>')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_order_details(order_id):
        """API endpoint for detailed order information"""
        try:
            # Use the new database method that includes user info
            order = app.db.get_order_with_user_info(str(order_id))
            if not order:
                return jsonify({
                    'status': 'error',
                    'message': 'Order not found'
                }), 404
            
            # Format order details for frontend
            enhanced_order = {
                'order_id': order['order_id'],
                'user_id': order['user_id'],
                'username': order['username'] or 'N/A',
                'user_full_name': f"{order['first_name'] or ''} {order['last_name'] or ''}".strip() or 'N/A',
                'service_id': order.get('service_id', ''),
                'service_name': order.get('service_name', 'N/A'),
                'quantity': order.get('quantity', 0),
                'price': float(order.get('price', 0)),
                'cost': float(order.get('cost', 0)),
                'profit': float(order.get('profit', 0)),
                'status': order.get('status', 'pending'),
                'link': order.get('link', ''),
                'order_date': order.get('order_date', '')
            }
            
            return jsonify({
                'status': 'success',
                'data': enhanced_order
            })
            
        except Exception as e:
            app.logger.error(f"API order details error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500
    
    @app.route('/api/user/<int:user_id>/details')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_user_details(user_id):
        """API endpoint for user details with history"""
        try:
            user_data = app.db.search_user_by_id(user_id)
            if user_data:
                # Enhanced user details
                enhanced_data = {
                    'id': user_data['user_id'],
                    'user_id': user_data['user_id'],
                    'username': user_data['username'] or 'N/A',
                    'first_name': user_data['first_name'] or '',
                    'last_name': user_data['last_name'] or '',
                    'balance': float(user_data['balance'] or 0.0),
                    'total_orders': int(user_data['total_orders'] or 0),
                    'total_spent': float(user_data['total_spent'] or 0.0),
                    'join_date': user_data['join_date'],
                    'last_order_date': user_data.get('last_order_date', None)
                }
                
                # Get recent orders if available
                try:
                    recent_orders = app.db.get_user_orders(user_id, limit=5)
                    enhanced_data['recent_orders'] = recent_orders
                except:
                    enhanced_data['recent_orders'] = []
                
                # Get recent transactions if available
                try:
                    recent_transactions = app.balance_manager.get_transaction_history(user_id, days=30)
                    enhanced_data['recent_transactions'] = recent_transactions[:5]  # Limit to 5
                except:
                    enhanced_data['recent_transactions'] = []
                
                return jsonify({'status': 'success', 'success': True, 'data': enhanced_data})
            else:
                return jsonify({'status': 'error', 'success': False, 'message': 'User not found'}), 404
        
        except Exception as e:
            app.logger.error(f"API user details error: {e}")
            return jsonify({'status': 'error', 'success': False, 'message': f'Error: {str(e)}'}), 500

    @app.route('/api/user/<int:user_id>/balance', methods=['POST'])
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def update_user_balance(user_id):
        """API endpoint for updating user balance"""
        try:
            data = request.get_json()
            adjustment = data.get('adjustment')
            reason = data.get('reason', 'Admin adjustment via web panel')
            
            if adjustment is None:
                return jsonify({
                    'status': 'error',
                    'message': 'Adjustment amount is required'
                }), 400
            
            # For web admin panel, use a default admin_id of 1 (or get from session if implemented)
            # TODO: Implement proper admin authentication and get real admin_id
            admin_id = 1  # Default web admin ID
            
            # Use balance manager to adjust balance with correct parameters
            success = app.balance_manager.admin_adjust_balance(
                user_id=user_id, 
                adjustment_amount=float(adjustment), 
                admin_id=admin_id,
                context=None,
                reason=reason
            )
            
            if success:
                return jsonify({
                    'status': 'success',
                    'message': 'Balance updated successfully'
                })
            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Failed to update balance'
                }), 500
                
        except Exception as e:
            app.logger.error(f"API balance update error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500
    
    @app.route('/api/dashboard/stats')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_dashboard_stats():
        """API endpoint for dashboard statistics"""
        try:
            # Get all statistics using correct method names
            total_users = app.db.get_user_count()
            total_orders = app.db.get_order_count()
            total_revenue = app.db.get_total_revenue()
            total_profit = app.db.get_total_profit()
            pending_recharges = len(app.balance_manager.get_pending_recharge_requests())
            
            # Get time-based statistics
            revenue_last_7_days = app.db.get_revenue_last_days(7)
            revenue_last_30_days = app.db.get_revenue_last_days(30)
            profit_last_7_days = app.db.get_profit_last_days(7)
            profit_last_30_days = app.db.get_profit_last_days(30)
            
            new_users_last_7_days = app.db.get_new_users_count(7)
            new_users_last_30_days = app.db.get_new_users_count(30)
            orders_last_7_days = app.db.get_orders_count_last_days(7)
            orders_last_30_days = app.db.get_orders_count_last_days(30)
            
            # Calculate profit margin and average order value
            profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
            avg_order_value = (total_revenue / total_orders) if total_orders > 0 else 0
            
            return jsonify({
                'status': 'success',
                'data': {
                    'total_users': total_users,
                    'total_orders': total_orders,
                    'total_revenue': total_revenue,
                    'total_profit': total_profit,
                    'pending_recharges': pending_recharges,
                    'revenue_last_7_days': revenue_last_7_days,
                    'revenue_last_30_days': revenue_last_30_days,
                    'profit_last_7_days': profit_last_7_days,
                    'profit_last_30_days': profit_last_30_days,
                    'new_users_last_7_days': new_users_last_7_days,
                    'new_users_last_30_days': new_users_last_30_days,
                    'orders_last_7_days': orders_last_7_days,
                    'orders_last_30_days': orders_last_30_days,
                    'profit_margin': round(profit_margin, 2),
                    'avg_order_value': round(avg_order_value, 2)
                }
            })
        except Exception as e:
            app.logger.error(f"API dashboard stats error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500
    
    @app.route('/api/edit_history')
    @conditional_limiter(app, app.config.get('API_RATE_LIMIT', '60 per minute'))
    def get_edit_history_api():
        """API endpoint for edit history with pagination"""
        try:
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 20))
            offset = (page - 1) * per_page
            
            # Get admin balance logs
            logs = app.db.get_admin_balance_logs(limit=per_page, offset=offset)
            total_logs = app.db.get_admin_logs_count()
            
            # Calculate pagination info
            total_pages = (total_logs + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            # Format logs for API response
            formatted_logs = []
            for log in logs:
                formatted_logs.append({
                    'log_id': log.get('log_id'),
                    'admin_id': log.get('admin_id'),
                    'user_id': log.get('user_id'),
                    'old_balance': float(log.get('old_balance', 0)),
                    'new_balance': float(log.get('new_balance', 0)),
                    'change_amount': float(log.get('change_amount', 0)),
                    'reason': log.get('reason', 'No reason provided'),
                    'timestamp': log.get('timestamp'),
                    'admin_username': log.get('admin_username', 'N/A'),
                    'target_username': log.get('target_username', 'N/A')
                })
            
            return jsonify({
                'status': 'success',
                'data': formatted_logs,
                'pagination': {
                    'current_page': page,
                    'total_pages': total_pages,
                    'total': total_logs,
                    'per_page': per_page,
                    'has_prev': has_prev,
                    'has_next': has_next
                }
            })
            
        except Exception as e:
            app.logger.error(f"API edit history error: {e}")
            return jsonify({
                'status': 'error',
                'message': f'Error: {str(e)}'
            }), 500
    
    @app.route('/api/health')
    def health_check():
        """Health check endpoint"""
        try:
            # Test database connection
            user_count = app.db.get_user_count()
            return jsonify({
                'status': 'healthy',
                'database': 'connected',
                'users': user_count,
                'timestamp': app.db.get_current_timestamp() if hasattr(app.db, 'get_current_timestamp') else None
            })
        except Exception as e:
            app.logger.error(f"Health check failed: {e}")
            return jsonify({
                'status': 'unhealthy',
                'error': str(e)
            }), 503

def configure_logging(app):
    """Configure application logging"""
    if not app.debug and not app.testing:
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(app.config.get('LOG_FILE', 'logs/app.log'))
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            app.config.get('LOG_FILE', 'logs/app.log'),
            maxBytes=app.config.get('LOG_MAX_BYTES', 10485760),
            backupCount=app.config.get('LOG_BACKUP_COUNT', 5)
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
        app.logger.info('Admin Panel startup')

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