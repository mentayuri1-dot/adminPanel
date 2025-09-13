"""
Test script to verify Supabase integration with the admin panel.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from supabase_admin_db import SupabaseAdminDatabase
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_supabase_admin_integration():
    """Test the Supabase admin integration"""
    try:
        # Initialize the Supabase admin database
        logger.info("Initializing Supabase admin database...")
        db = SupabaseAdminDatabase()
        
        # Test getting user count
        logger.info("Testing user count retrieval...")
        user_count = db.get_user_count()
        logger.info(f"User count: {user_count}")
        
        # Test getting order count
        logger.info("Testing order count retrieval...")
        order_count = db.get_order_count()
        logger.info(f"Order count: {order_count}")
        
        # Test getting total revenue
        logger.info("Testing total revenue retrieval...")
        total_revenue = db.get_total_revenue()
        logger.info(f"Total revenue: {total_revenue}")
        
        # Test getting total profit
        logger.info("Testing total profit retrieval...")
        total_profit = db.get_total_profit()
        logger.info(f"Total profit: {total_profit}")
        
        # Test getting pending recharge requests
        logger.info("Testing pending recharge requests retrieval...")
        pending_requests = db.get_pending_recharge_requests()
        logger.info(f"Pending requests: {len(pending_requests)}")
        
        logger.info("All admin tests completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Error during admin testing: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    logger.info("Starting Supabase admin integration tests...")
    success = test_supabase_admin_integration()
    if success:
        logger.info("All admin tests passed!")
    else:
        logger.error("Some admin tests failed!")
        sys.exit(1)