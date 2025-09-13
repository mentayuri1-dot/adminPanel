"""
Supabase database wrapper for the admin panel.
This allows the admin panel to work with Supabase data.
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from supabase_api_client import SupabaseClient
from supabase_config import SupabaseConfig
import logging
from datetime import datetime
from typing import List, Dict, Optional, Any

logger = logging.getLogger(__name__)

class SupabaseAdminDatabase:
    def __init__(self):
        """Initialize Supabase client with configuration"""
        try:
            config = SupabaseConfig()
            self.client = SupabaseClient(
                supabase_url=config.SUPABASE_URL,
                anon_key=config.ANON_KEY,
                service_role_key=config.SERVICE_ROLE_KEY
            )
            logger.info("Supabase admin client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase admin client: {e}")
            raise
    
    def get_user_count(self, bot_type: str = None) -> int:
        """Get total user count"""
        try:
            # For now, we'll get all users
            # In a more advanced implementation, you might have a bot_type field
            users = self.client.select("users", use_service_role=True)
            return len(users)
        except Exception as e:
            logger.error(f"Error getting user count from Supabase: {e}")
            return 0
    
    def get_order_count(self, bot_type: str = None) -> int:
        """Get total order count"""
        try:
            orders = self.client.select("orders", use_service_role=True)
            return len(orders)
        except Exception as e:
            logger.error(f"Error getting order count from Supabase: {e}")
            return 0
    
    def get_total_revenue(self, bot_type: str = None) -> float:
        """Get total revenue"""
        try:
            orders = self.client.select("orders", use_service_role=True)
            return sum(float(order.get("price", 0)) for order in orders)
        except Exception as e:
            logger.error(f"Error getting total revenue from Supabase: {e}")
            return 0.0
    
    def get_total_profit(self, bot_type: str = None) -> float:
        """Get total profit"""
        try:
            orders = self.client.select("orders", use_service_role=True)
            return sum(float(order.get("price", 0)) - float(order.get("cost", 0)) for order in orders)
        except Exception as e:
            logger.error(f"Error getting total profit from Supabase: {e}")
            return 0.0
    
    def get_pending_recharge_requests(self, bot_type: str = None) -> List[Dict[str, Any]]:
        """Get pending recharge requests"""
        try:
            requests = self.client.select(
                "recharge_requests", 
                {"status": "eq.pending"}, 
                use_service_role=True
            )
            return requests
        except Exception as e:
            logger.error(f"Error getting pending recharge requests from Supabase: {e}")
            return []
    
    def get_revenue_last_days(self, days: int, bot_type: str = None) -> float:
        """Get revenue for the last N days"""
        try:
            # This is a simplified implementation
            # In a real implementation, you would filter by date
            orders = self.client.select("orders", use_service_role=True)
            return sum(float(order.get("price", 0)) for order in orders)
        except Exception as e:
            logger.error(f"Error getting revenue for last {days} days from Supabase: {e}")
            return 0.0
    
    def get_profit_last_days(self, days: int, bot_type: str = None) -> float:
        """Get profit for the last N days"""
        try:
            # This is a simplified implementation
            # In a real implementation, you would filter by date
            orders = self.client.select("orders", use_service_role=True)
            return sum(float(order.get("price", 0)) - float(order.get("cost", 0)) for order in orders)
        except Exception as e:
            logger.error(f"Error getting profit for last {days} days from Supabase: {e}")
            return 0.0
    
    def get_new_users_count(self, days: int, bot_type: str = None) -> int:
        """Get new users count for the last N days"""
        try:
            # This is a simplified implementation
            # In a real implementation, you would filter by date
            users = self.client.select("users", use_service_role=True)
            return len(users)
        except Exception as e:
            logger.error(f"Error getting new users count for last {days} days from Supabase: {e}")
            return 0
    
    def get_orders_count_last_days(self, days: int, bot_type: str = None) -> int:
        """Get orders count for the last N days"""
        try:
            # This is a simplified implementation
            # In a real implementation, you would filter by date
            orders = self.client.select("orders", use_service_role=True)
            return len(orders)
        except Exception as e:
            logger.error(f"Error getting orders count for last {days} days from Supabase: {e}")
            return 0
    
    def get_all_users(self, bot_type: str = None) -> List[Dict[str, Any]]:
        """Get all users"""
        try:
            users = self.client.select("users", use_service_role=True)
            return users
        except Exception as e:
            logger.error(f"Error getting all users from Supabase: {e}")
            return []
    
    def search_user_by_id(self, user_id: int, bot_type: str = None) -> Optional[Dict[str, Any]]:
        """Search user by ID"""
        try:
            users = self.client.select("users", {"user_id": f"eq.{user_id}"}, use_service_role=True)
            return users[0] if users else None
        except Exception as e:
            logger.error(f"Error searching user by ID {user_id} from Supabase: {e}")
            return None
    
    def get_user_orders(self, user_id: int, limit: int = 10, bot_type: str = None) -> List[Dict[str, Any]]:
        """Get user orders"""
        try:
            orders = self.client.select(
                "orders", 
                {"user_id": f"eq.{user_id}"}, 
                limit=limit,
                use_service_role=True
            )
            return orders
        except Exception as e:
            logger.error(f"Error getting orders for user {user_id} from Supabase: {e}")
            return []
    
    def get_order_details(self, order_id: str, bot_type: str = None) -> Optional[Dict[str, Any]]:
        """Get order details"""
        try:
            orders = self.client.select("orders", {"order_id": f"eq.{order_id}"}, use_service_role=True)
            return orders[0] if orders else None
        except Exception as e:
            logger.error(f"Error getting order details for {order_id} from Supabase: {e}")
            return None
    
    def update_order_status(self, order_id: str, status: str, bot_type: str = None) -> bool:
        """Update order status"""
        try:
            result = self.client.update(
                "orders", 
                {"status": status}, 
                {"order_id": f"eq.{order_id}"}, 
                use_service_role=True
            )
            logger.info(f"Order {order_id} status updated to {status} in Supabase")
            return True
        except Exception as e:
            logger.error(f"Error updating order {order_id} status in Supabase: {e}")
            return False
    
    def update_recharge_request_status(self, request_id: int, status: str, admin_id: int = None, bot_type: str = None) -> bool:
        """Update recharge request status"""
        try:
            update_data = {
                "status": status,
                "processed_date": datetime.now().isoformat()
            }
            
            if admin_id:
                update_data["admin_id"] = admin_id
                
            result = self.client.update(
                "recharge_requests", 
                update_data, 
                {"request_id": f"eq.{request_id}"}, 
                use_service_role=True
            )
            logger.info(f"Recharge request {request_id} updated to status {status} in Supabase")
            return True
        except Exception as e:
            logger.error(f"Error updating recharge request {request_id} in Supabase: {e}")
            return False
    
    def get_admin_balance_logs(self, admin_id: int = None, limit: int = 50, bot_type: str = None) -> List[Dict[str, Any]]:
        """Get admin balance logs"""
        try:
            if admin_id:
                logs = self.client.select(
                    "admin_balance_logs", 
                    {"admin_id": f"eq.{admin_id}"}, 
                    limit=limit,
                    use_service_role=True
                )
            else:
                logs = self.client.select(
                    "admin_balance_logs", 
                    limit=limit,
                    use_service_role=True
                )
            return logs
        except Exception as e:
            logger.error(f"Error getting admin balance logs from Supabase: {e}")
            return []

# Global instance for easy access
supabase_admin_db = SupabaseAdminDatabase()