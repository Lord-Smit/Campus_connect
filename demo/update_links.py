import os

# Path to your Django app's templates folder
templates_path = r"myapp/templates"

# Mapping of old file names to Django url names
link_map = {
    'index.html': "{% url 'index' %}",
    'admin.html': "{% url 'admin_page' %}",
    'club.html': "{% url 'club' %}",
    'events.html': "{% url 'events' %}",
    'faculty.html': "{% url 'faculty' %}",
    'internships.html': "{% url 'internships' %}",
    'login.html': "{% url 'login' %}",
    'logout.html': "{% url 'logout' %}",
    'mentorship.html': "{% url 'mentorship' %}",
    'profile.html': "{% url 'profile' %}",
    'report.html': "{% url 'report' %}",
    'role-request.html': "{% url 'role_request' %}",
    'signup.html': "{% url 'signup' %}",
    'student_dash.html': "{% url 'student_dash' %}",
    'study-material.html': "{% url 'study_material' %}",
}

# Loop through all HTML files
for filename in os.listdir(templates_path):
    if filename.endswith(".html"):
        file_path = os.path.join(templates_path, filename)

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Add {% load static %} if missing
        if "{% load static %}" not in content:
            content = "{% load static %}\n" + content

        # Replace links
        for old, new in link_map.items():
            content = content.replace(f'href="{old}"', f'href="{new}"')
            content = content.replace(f"href='{old}'", f"href='{new}'")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

print("✅ All HTML links updated to use {% url %} format.")
