import sys
import os
sys.path.insert(0, os.path.abspath('.'))

# Add the project root to sys.path to resolve the platform conflict
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Remove any cached 'platform' module to avoid conflicts
if 'platform' in sys.modules:
    del sys.modules['platform']

import platform  # This will now reference the standard library module

# Now add our local modules
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

# Import the API modules using absolute paths
from api_platform.api.main import app

print("Successfully imported auth API")