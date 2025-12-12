import os
import sys
import django

# Setup Django
sys.path.append('E:\\Campus_connect-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')
django.setup()

from myapp.models import Faculty, User

print("=" * 60)
print("FIXING FACULTY PROFILES")
print("=" * 60)

# Function to create or update faculty profile
def create_or_update_faculty(username, name, faculty_id, department="Computer Science", designation="Professor"):
    try:
        user = User.objects.get(username=username)
        faculty, created = Faculty.objects.get_or_create(user=user)
        
        faculty.name = name
        faculty.faculty_id = faculty_id
        faculty.department = department
        faculty.designation = designation
        faculty.role = 'faculty'
        faculty.save()
        
        status = "CREATED" if created else "UPDATED"
        print(f"✓ {status}: {username} -> {name} (Faculty ID: {faculty_id})")
        return True
    except User.DoesNotExist:
        print(f"✗ ERROR: User '{username}' not found")
        return False

# Fix existing faculty profiles
print("\n1. Updating existing faculty with empty names:")
create_or_update_faculty('zala', 'Dr. Zala', 'FAC001', 'Computer Science', 'Assistant Professor')
create_or_update_faculty('PRIYA2211', 'Dr. Priya', 'FAC002', 'Mathematics', 'Associate Professor')

# Create missing faculty profiles
print("\n2. Creating missing faculty profiles:")
create_or_update_faculty('smit', 'Dr. Smit', 'FAC003', 'Engineering', 'Professor')

print("\n" + "=" * 60)
print("✅ FACULTY PROFILES FIXED!")
print("=" * 60)

# Verify
print("\n📋 Final Status:")
for user in User.objects.filter(is_staff=True):
    try:
        faculty = Faculty.objects.get(user=user)
        print(f"✓ {user.username:15} -> {faculty.name:20} ({faculty.faculty_id})")
    except Faculty.DoesNotExist:
        print(f"✗ {user.username:15} -> NO PROFILE")
