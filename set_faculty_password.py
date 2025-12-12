import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')
django.setup()

from django.contrib.auth.models import User

# Set a known password for the faculty user
username = "PRIYA2211"
new_password = "faculty123"

try:
    user = User.objects.get(username=username)
    user.set_password(new_password)
    user.save()
    print(f"✅ Password updated successfully!")
    print(f"\nFaculty Login Credentials:")
    print(f"Username: {username}")
    print(f"Password: {new_password}")
except User.DoesNotExist:
    print(f"User {username} not found!")
