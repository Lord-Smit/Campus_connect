from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ----------------------------
# Student Model
# ----------------------------
class Student(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, default='student')
    roll_no = models.CharField(max_length=20, unique=True, null=True, blank=True)
    course = models.CharField(max_length=100, null=True, blank=True)
    college = models.CharField(max_length=100, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    year = models.CharField(max_length=10, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    
    # New fields
    dob = models.DateField(null=True, blank=True, verbose_name="Date of Birth")
    gender = models.CharField(max_length=10, null=True, blank=True, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    address = models.TextField(null=True, blank=True)
    parent_name = models.CharField(max_length=100, null=True, blank=True, verbose_name="Parent/Guardian Name")
    parent_contact = models.CharField(max_length=15, null=True, blank=True, verbose_name="Parent/Guardian Contact")
    semester = models.CharField(max_length=10, null=True, blank=True)
    admission_date = models.DateField(null=True, blank=True, verbose_name="Date of Admission")
    profile_picture_url = models.URLField(max_length=500, null=True, blank=True, verbose_name="Profile Picture URL")

    def __str__(self):
        return self.name


# ----------------------------
# Faculty Model
# ----------------------------
class Faculty(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, default='faculty')
    faculty_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    designation = models.CharField(max_length=100, null=True, blank=True)
    
    # New Profile Fields
    phone = models.CharField(max_length=15, null=True, blank=True)
    office_location = models.CharField(max_length=100, null=True, blank=True, verbose_name="Office/Cabin")
    qualification = models.CharField(max_length=200, null=True, blank=True, help_text="e.g. Ph.D. in Computer Science")
    specialization = models.CharField(max_length=200, null=True, blank=True)
    experience_years = models.IntegerField(null=True, blank=True, verbose_name="Experience (Years)")
    date_of_joining = models.DateField(null=True, blank=True)
    linkedin_url = models.URLField(max_length=500, null=True, blank=True, verbose_name="LinkedIn Profile")
    profile_picture_url = models.URLField(max_length=500, null=True, blank=True)
    gender = models.CharField(max_length=10, null=True, blank=True, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    dob = models.DateField(null=True, blank=True, verbose_name="Date of Birth")
    profile_completed = models.BooleanField(default=False, verbose_name="Profile Completed")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_faculty', verbose_name="Created By")

    def __str__(self):
        return self.name


# ----------------------------
# Admin Profile Model
# ----------------------------
class AdminProfile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    admin_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    office = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name


# ----------------------------
# Club Model
# ----------------------------
class Club(models.Model):
    name = models.CharField(max_length=100)
    club_leader = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    created_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name="clubs")
    status = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.name


# ----------------------------
# Event Model
# ----------------------------

class Event(models.Model):
    created_by = models.ForeignKey(Faculty, on_delete=models.CASCADE, null=True, blank=True)
    event_name = models.CharField(max_length=255)
    event_date = models.DateField()
    event_time = models.TimeField()
    event_venue = models.CharField(max_length=255)
    event_description = models.TextField()


    def __str__(self):
        return self.event_name


# ----------------------------
# Internship Model
# ----------------------------
class Internship(models.Model):
    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    duration = models.CharField(max_length=100, help_text="e.g., 3-6 months")
    location = models.CharField(max_length=200, help_text="e.g., Remote, Bangalore")
    stipend = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., ₹15,000/month")
    skills_required = models.TextField(help_text="Required skills/technologies")
    deadline = models.DateField(help_text="Application deadline")
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="internships", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.company_name}"


# ----------------------------
# Internship Registration Model
# ----------------------------
class InternshipRegistration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="internship_registrations")
    internship = models.ForeignKey(Internship, on_delete=models.CASCADE, related_name="student_registrations")
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    cover_letter = models.TextField(help_text="Why are you interested in this internship?")
    additional_notes = models.TextField(blank=True, null=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'internship')

    def __str__(self):
        return f"{self.student.name} → {self.internship.title}"





# ----------------------------
# Study Material Model
# ----------------------------
class StudyMaterial(models.Model):
    title = models.CharField(max_length=200)
    department = models.CharField(max_length=100, default='General')
    file = models.FileField(upload_to='study_materials/', blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="study_materials")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


# ----------------------------
# Student-Club Registration
# ----------------------------
class StudentClubRegistration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="club_registrations")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="student_registrations")

    def __str__(self):
        return f"{self.student.name} → {self.club.name}"


# ----------------------------
# Student-Event Registration
# ----------------------------
class StudentEventRegistration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="event_registrations")
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="student_registrations")
    phone = models.CharField(max_length=15, null=True, blank=True)
    team_name = models.CharField(max_length=100, null=True, blank=True)
    additional_notes = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'event')

    def __str__(self):
        return f"{self.student.name} → {self.event.name}"


# ----------------------------
# Club Request Model
# ----------------------------
class ClubRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="club_requests")
    # For joining existing clubs
    club = models.ForeignKey(Club, on_delete=models.CASCADE, null=True, blank=True, related_name="join_requests")
    # For requesting new clubs
    club_name = models.CharField(max_length=100, null=True, blank=True)
    club_leader = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    reason = models.TextField(help_text="Why do you want to start this club?", null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.club_name} - {self.student.name} ({self.status})"


# ----------------------------
# Report Issue Model
# ----------------------------
class Report(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('resolved', 'Resolved'),
        ('in_progress', 'In Progress'),
    ]
    
    CATEGORY_CHOICES = [
        ('technical', 'Technical Glitch'),
        ('content', 'Content Error'),
        ('access', 'Access/Permission Issue'),
        ('suggestion', 'Feature Suggestion'),
        ('behavioral', 'Behavioral'),
        ('other', 'Other'),
    ]
    
    REPORTER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('faculty', 'Faculty'),
    ]
    
    # Reporter Information
    reporter_type = models.CharField(max_length=20, choices=REPORTER_TYPE_CHOICES)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, null=True, blank=True, related_name="reports")
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, null=True, blank=True, related_name="reports")
    
    # Report Details
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        reporter_name = self.student.name if self.student else (self.faculty.name if self.faculty else "Unknown")
        return f"{self.title} - {reporter_name} ({self.status})"
    
    class Meta:
        ordering = ['-created_at']
