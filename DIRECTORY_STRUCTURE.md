# Repository Structure

```
supabase-admin-panel/
├── .gitignore                  # Git ignore file
├── README.md                   # Project documentation
├── requirements.txt            # Python dependencies
├── SUPABASE_SCHEMA.sql         # Database schema for Supabase
├── SUPABASE_ADMIN_GUIDE.md     # Supabase integration guide
├── SUMMARY.md                  # Summary of integration
├── app_factory.py              # Main Flask application factory
├── unified_app_factory.py      # Unified application factory for both bots
├── supabase_api_client.py      # Supabase API client
├── supabase_config.py          # Supabase configuration
├── supabase_admin_db.py        # Supabase database wrapper for admin
├── supabase_requirements.txt   # Supabase-specific requirements
├── test_supabase_admin.py      # Test script for Supabase integration
├── wsgi.py                     # WSGI entry point
├── static/                     # Static files
│   ├── css/                    # CSS stylesheets
│   │   └── style.css           # Main stylesheet
│   └── js/                     # JavaScript files
│       └── main.js             # Main JavaScript file
└── templates/                  # HTML templates
    ├── base.html               # Base template
    ├── dashboard.html          # Dashboard template
    ├── edit_history.html       # Edit history template
    ├── error.html              # Error template
    ├── login.html              # Login template
    ├── orders.html             # Orders management template
    ├── recharges.html          # Recharge requests template
    ├── unified_dashboard.html  # Unified dashboard template
    ├── users.html              # Users management template
    └── partials/               # Partial templates
        └── _confirm_modal.html # Confirmation modal
```

## Key Components

### Core Application
- **app_factory.py**: Main Flask application factory with Supabase integration
- **unified_app_factory.py**: Alternative factory for unified bot management
- **wsgi.py**: WSGI entry point for deployment

### Supabase Integration
- **supabase_api_client.py**: Main Supabase API client
- **supabase_config.py**: Configuration management
- **supabase_admin_db.py**: Database wrapper for admin operations
- **SUPABASE_SCHEMA.sql**: Database schema for Supabase tables

### Frontend
- **static/**: CSS and JavaScript files
- **templates/**: HTML templates for all pages

### Documentation
- **README.md**: Main project documentation
- **SUPABASE_ADMIN_GUIDE.md**: Detailed integration guide
- **SUMMARY.md**: Integration summary

### Testing
- **test_supabase_admin.py**: Test script for Supabase integration