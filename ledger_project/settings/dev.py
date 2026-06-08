from .base import *

DEBUG = True

CORS_ALLOW_ALL_ORIGINS = True

# Override DB user to local macOS username for dev
DATABASES['default']['USER'] = config('DB_USER', default='saurabhbhoyar')
