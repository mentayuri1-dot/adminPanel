# Supabase Integration for Admin Panel

## Overview

This guide explains how to integrate Supabase with your admin panel to control both Telegram bots (TelegramResellerBot and VipBot).

## Prerequisites

1. Your Supabase self-hosted instance is running at: `http://tgbots-supabase-ea2468-31-220-87-209.traefik.me`
2. You have the Supabase API keys from your [99.txt](file:///e:/Projects/Python/99.txt) file
3. The required tables have been created in your Supabase instance

## Files Created

The following files have been added to your admin panel:

- **[supabase_api_client.py](file:///e:/Projects/Python/adminPanel/supabase_api_client.py)** - Main Supabase API client
- **[supabase_config.py](file:///e:/Projects/Python/adminPanel/supabase_config.py)** - Configuration loader
- **[supabase_admin_db.py](file:///e:/Projects/Python/adminPanel/supabase_admin_db.py)** - Database wrapper for admin operations
- **[supabase_requirements.txt](file:///e:/Projects/Python/adminPanel/supabase_requirements.txt)** - Dependencies
- **[test_supabase_admin.py](file:///e:/Projects/Python/adminPanel/test_supabase_admin.py)** - Test script

## Installation

1. Install the required dependencies:
   ```bash
   cd adminPanel
   pip install -r supabase_requirements.txt
   ```

2. Set environment variables (recommended):
   ```bash
   export USE_SUPABASE=true
   ```

## Configuration

To enable Supabase integration, you need to:

1. **Set environment variables**:
   ```bash
   export USE_SUPABASE=true
   ```

2. **Or modify the app_factory.py** to use Supabase by default:
   ```python
   # In init_database function, change the condition to:
   if SUPABASE_AVAILABLE:  # Always try Supabase first
       try:
           app.db = supabase_admin_db
           app.logger.info("Using Supabase database")
       except Exception as e:
           app.logger.warning(f"Failed to initialize Supabase database: {e}")
           # Fallback to SQLite
   ```

## Testing the Integration

Run the test script to verify the integration works:

```bash
cd adminPanel
python test_supabase_admin.py
```

## Using Supabase in the Admin Panel

Once configured, the admin panel will use Supabase for all data operations. You can access the Supabase-specific dashboard at:

```
/supabase-dashboard
```

This route provides the same information as the main dashboard but explicitly uses Supabase data.

## Key Features

### Unified Dashboard
- View combined statistics from both bots
- Real-time data from Supabase
- Enhanced analytics capabilities

### User Management
- View all users from both bots
- Search and filter users
- Update user information

### Order Management
- View all orders from both bots
- Update order statuses
- Track order performance

### Recharge Management
- Process pending recharge requests
- View recharge history
- Update request statuses

### Analytics
- Revenue and profit tracking
- User growth monitoring
- Order statistics

## Environment Variables

For security, it's recommended to use environment variables:

```env
USE_SUPABASE=true
SUPABASE_URL=http://tgbots-supabase-ea2468-31-220-87-209.traefik.me
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
```

## Troubleshooting

### Connection Issues
- Verify the Supabase instance is running
- Check that the URL is correct
- Ensure API keys are valid

### 404 Errors
- Make sure the required tables exist in Supabase
- Verify the table names match the expected schema

### Performance Issues
- Check network connectivity to the Supabase instance
- Monitor Supabase logs for errors

## Next Steps

1. Create the required tables in your Supabase instance
2. Set up environment variables
3. Test the integration with the test script
4. Run the admin panel and verify Supabase data is displayed
5. Gradually migrate admin operations to use Supabase

The integration is designed to work as a drop-in replacement for your existing database operations while providing enhanced capabilities through Supabase.