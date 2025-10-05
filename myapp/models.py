from django.db import models
from django.contrib.auth.models import User


# ----------------------------
# Student Model
# ----------------------------
class Student(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, default='student')
    roll_no = models.CharField(max_length=20, unique=True, null=True, blank=True)
    course = models.CharField(max_length=100, null=True, blank=True)
    college = models.CharField(max_length=100,null=True, blank=True)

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
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name="clubs")
    status = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.name


# ----------------------------
# Event Model
# ----------------------------
class Event(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    date = models.DateTimeField(blank=True, null=True)
    created_by = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name="events")
    status = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.name


# ----------------------------
# Internship Model
# ----------------------------
class Internship(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="internships")

    def __str__(self):
        return self.title


# ----------------------------
# Study Material Model
# ----------------------------
class StudyMaterial(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, null=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="study_materials")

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

    def __str__(self):
        return f"{self.student.name} → {self.event.name}"
