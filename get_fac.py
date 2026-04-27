import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')

import django
django.setup()

from django.contrib.auth.models import User
from myapp.models import Faculty

# Try to find an existing faculty
faculty = Faculty.objects.first()

if not faculty:
    # create a faculty
    user = User.objects.create_user(username='testfaculty', password='password123', email='testfaculty@example.com')
    faculty = Faculty.objects.create(user=user, name='Test Faculty', faculty_id='FAC001')
    print("Created new faculty!")
    print(f"Faculty ID/Username: {user.username}")
    print("Password: password123")
else:
    # We found an existing faculty. Let's just set the password to a known value
    user = faculty.user
    user.set_password('password123')
    user.save()
    print("Found existing faculty and reset password!")
    print(f"Faculty ID: {faculty.faculty_id}")
    print(f"Username: {user.username}")
    print("Password: password123")
