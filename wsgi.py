#!/usr/bin/env python3
"""
WSGI Entry Point for Production Deployment
This file is used by production WSGI servers like Gunicorn, uWSGI, or mod_wsgi
"""

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / 'src'))

from adminPanel.app_factory import create_app
from production_config import get_config

# Create Flask application instance
config_class = get_config()
application = create_app(config_class)

if __name__ == "__main__":
    # For development testing
    application.run(host='0.0.0.0', port=5000, debug=False)