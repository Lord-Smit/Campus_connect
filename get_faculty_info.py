import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')
django.setup()

from myapp.models import Faculty
from django.contrib.auth.models import User

print("\n=== FACULTY CREDENTIALS ===\n")

faculties = Faculty.objects.all()

if not faculties:
    print("No faculty members found in the database.")
else:
    for faculty in faculties:
        if faculty.user:
            print(f"Name: {faculty.name}")
            print(f"Faculty ID: {faculty.faculty_id}")
            print(f"Username: {faculty.user.username}")
            print(f"Department: {faculty.department}")
            print(f"Designation: {faculty.designation}")
            print("-" * 50)
        else:
            print(f"Name: {faculty.name} (No user account linked)")
            print("-" * 50)

print(f"\nTotal faculty members: {faculties.count()}")
print("\nNote: Passwords are hashed and cannot be retrieved.")
print("If you need to reset a password, use: python manage.py changepassword <username>")
