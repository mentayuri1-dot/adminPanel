# Supabase Admin Panel for Telegram Bots

A Flask-based admin panel for managing Telegram bots with Supabase integration.

## Overview

This admin panel provides a unified interface for managing multiple Telegram bots (TelegramResellerBot and VipBot) with Supabase as the backend database. It offers real-time analytics, user management, order tracking, and recharge request processing.

## Features

- **Unified Dashboard**: Manage both Telegram bots from a single interface
- **Real-time Analytics**: Get real-time data from Supabase
- **User Management**: View and manage users from both bots
- **Order Tracking**: Monitor orders and update statuses
- **Recharge Processing**: Handle payment requests and approvals
- **Advanced Reporting**: Powerful SQL queries for better insights
- **Scalable Architecture**: PostgreSQL backend that can handle growth

## Prerequisites

- Python 3.8+
- Supabase self-hosted instance
- Flask
- PostgreSQL database in Supabase

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd supabase-admin-panel
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   export USE_SUPABASE=true
   export SUPABASE_URL=your_supabase_url
   export SUPABASE_ANON_KEY=your_anon_key
   export SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
   ```

4. Create Supabase tables using the provided SQL schema:
   ```sql
   -- Run the commands in SUPABASE_SCHEMA.sql
   ```

## Usage

1. Start the admin panel:
   ```bash
   python wsgi.py
   ```

2. Access the admin panel at `http://localhost:5000`

3. Use the following routes:
   - `/` - Main dashboard
   - `/supabase-dashboard` - Supabase-specific dashboard
   - `/users` - User management
   - `/orders` - Order management
   - `/recharges` - Recharge request processing

## Configuration

The admin panel can be configured using environment variables:

- `USE_SUPABASE` - Enable/disable Supabase integration
- `SUPABASE_URL` - Supabase instance URL
- `SUPABASE_ANON_KEY` - Anonymous API key
- `SUPABASE_SERVICE_ROLE_KEY` - Service role API key

## Database Schema

The required database schema is provided in `SUPABASE_SCHEMA.sql`. This includes tables for:
- Users
- Orders
- User balances
- Balance transactions
- Recharge requests
- Admin balance logs

## Testing

Run the test suite to verify the integration:
```bash
python test_supabase_admin.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please open an issue on the repository or contact the maintainers.