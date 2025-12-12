import os
import sys
import django

# Setup Django
sys.path.append('E:\\Campus_connect-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')
django.setup()

from myapp.models import Faculty, User

print("=" * 60)
print("FACULTY PROFILE STATUS CHECK")
print("=" * 60)

# Check all staff users
staff_users = User.objects.filter(is_staff=True)
print(f"\n📋 Total Staff Users: {staff_users.count()}\n")

for user in staff_users:
    try:
        faculty = Faculty.objects.get(user=user)
        name_status = f"'{faculty.name}'" if faculty.name else "❌ EMPTY"
        fid_status = f"'{faculty.faculty_id}'" if faculty.faculty_id else "❌ EMPTY"
        print(f"✓ User: {user.username:15} -> Name: {name_status:20} FID: {fid_status}")
    except Faculty.DoesNotExist:
        print(f"✗ User: {user.username:15} -> ❌ NO FACULTY PROFILE EXISTS")

print("\n" + "=" * 60)
print("SOLUTION: Users without Faculty profiles need to be created")
print("=" * 60)
