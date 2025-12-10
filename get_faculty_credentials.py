import sqlite3

# Connect to the database
conn = sqlite3.connect('/home/smit07/projects/Campus_connect/db.sqlite3')
cursor = conn.cursor()

# Get faculty data with their user credentials
query = """
SELECT 
    f.faculty_id,
    f.name,
    f.department,
    f.designation,
    u.username,
    u.password
FROM myapp_faculty f
LEFT JOIN auth_user u ON f.user_id = u.id
"""

cursor.execute(query)
rows = cursor.fetchall()

# Print header
print("=" * 120)
print(f"{'Faculty ID':<15} {'Name':<25} {'Department':<20} {'Designation':<20} {'Username':<15} {'Password (Hashed)':<30}")
print("=" * 120)

# Print data
for row in rows:
    faculty_id, name, dept, desig, username, password = row
    faculty_id = faculty_id or "N/A"
    name = name or "N/A"
    dept = dept or "N/A"
    desig = desig or "N/A"
    username = username or "N/A"
    password = password or "N/A"
    print(f"{faculty_id:<15} {name:<25} {dept:<20} {desig:<20} {username:<15} {password:<30}")

print("=" * 120)
print(f"\nTotal Faculty Records: {len(rows)}")

conn.close()
