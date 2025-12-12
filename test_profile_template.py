import os
import sys
import django

# Setup Django
sys.path.append('E:\\Campus_connect-main')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'demo.settings')
django.setup()

from django.template.loader import get_template
from myapp.models import Faculty, User

try:
    # Try to load the template
    template = get_template('faculty/f_profile.html')
    print("✓ Template loaded successfully!")
    
    # Try to render with a test context
    user = User.objects.filter(is_staff=True).first()
    if user:
        faculty = Faculty.objects.get(user=user)
        context = {'faculty': faculty}
        
        html = template.render(context)
        print(f"✓ Template rendered successfully! ({len(html)} characters)")
        print(f"✓ Faculty: {faculty.name}")
    else:
        print("⚠ No staff user found for testing")
        
except Exception as e:
    print(f"✗ ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
