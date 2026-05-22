import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'qabifly.settings')
import django
django.setup()
from django.contrib.auth import get_user_model

User = get_user_model()
email = 'zikreameen@gmail.com'
password = 'adminpass'
full_name = 'Admin'
if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(email=email, password=password, full_name=full_name)
    print('superuser created')
else:
    print('superuser already exists')
