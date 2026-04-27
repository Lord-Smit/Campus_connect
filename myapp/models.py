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
    profile_picture = models.ImageField(upload_to='faculty_pics/', null=True, blank=True)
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





DEPARTMENT_CHOICES = [
    ('Computer Science', 'Computer Science & Engineering'),
    ('Information Technology', 'Information Technology'),
    ('Mechanical', 'Mechanical Engineering'),
    ('Civil', 'Civil Engineering'),
    ('Electrical', 'Electrical Engineering'),
    ('Electronics', 'Electronics & Communication'),
    ('Applied Sciences', 'Applied Sciences / Mathematics'),
    ('MBA', 'Business Administration (MBA)'),
    ('Pharmacy', 'Pharmacy'),
    ('General', 'General'),
    ('Other', 'Other'),
]

# ----------------------------
# Study Material Model
# ----------------------------
class StudyMaterial(models.Model):
    title = models.CharField(max_length=200)
    department = models.CharField(max_length=100, choices=DEPARTMENT_CHOICES, default='General')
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

    class Meta:
        unique_together = ('student', 'club')  # prevent duplicate club registrations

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
        return f"{self.student.name} → {self.event.event_name}"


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
    club = models.ForeignKey('Club', on_delete=models.SET_NULL, null=True, blank=True, related_name='club_requests')
    club_name = models.CharField(max_length=100)
    club_leader = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField()
    department = models.CharField(max_length=100)
    reason = models.TextField(help_text="Why do you want to start this club?")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        """Auto-set reviewed_at when status changes from pending to approved/rejected."""
        if self.pk:
            try:
                old = ClubRequest.objects.get(pk=self.pk)
                if old.status == 'pending' and self.status in ('approved', 'rejected'):
                    self.reviewed_at = timezone.now()
            except ClubRequest.DoesNotExist:
                pass
        super().save(*args, **kwargs)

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
    
    def clean(self):
        """Ensure at least one reporter (student or faculty) is always present."""
        from django.core.exceptions import ValidationError
        if not self.student and not self.faculty:
            raise ValidationError("A report must have either a student or faculty reporter.")

    def __str__(self):
        reporter_name = self.student.name if self.student else (self.faculty.name if self.faculty else "Unknown")
        return f"{self.title} - {reporter_name} ({self.status})"

    class Meta:
        ordering = ['-created_at']


# ----------------------------
# Sports Week Models
# ----------------------------
class SportsWeek(models.Model):
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ]
    event_name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='sports_weeks')

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.event_name


class Sport(models.Model):
    SPORT_TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('team', 'Team'),
    ]
    sports_week = models.ForeignKey(SportsWeek, on_delete=models.CASCADE, related_name='sports')
    sport_name = models.CharField(max_length=100)
    sport_type = models.CharField(max_length=20, choices=SPORT_TYPE_CHOICES, default='individual')
    rules = models.TextField(help_text='Rules and regulations for this sport')
    max_participants = models.IntegerField(help_text='Maximum number of participants allowed')
    current_participants = models.IntegerField(default=0)
    registration_deadline = models.DateTimeField()

    @property
    def get_registration_count(self):
        if self.sport_type == 'team':
            return self.teams.count()
        return self.registrations.count()
    
    # Tournament fields
    tournament_type = models.CharField(max_length=50, default='single_elimination', choices=[('single_elimination', 'Single Elimination')])
    is_tournament_started = models.BooleanField(default=False)
    tournament_winner = models.ForeignKey('Team', on_delete=models.SET_NULL, null=True, blank=True, related_name='tournament_wins')
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sport_name']

    @property
    def can_register(self):
        return timezone.now() <= self.registration_deadline and self.current_participants < self.max_participants

    def __str__(self):
        return f"{self.sport_name} ({self.sports_week.event_name})"


class SportRegistration(models.Model):
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='sport_registrations')
    team_name = models.CharField(max_length=100, blank=True, null=True, help_text='For team sports only')
    additional_notes = models.TextField(blank=True, null=True)
    registration_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registration_date']
        unique_together = [('student', 'sport')]

    def __str__(self):
        return f"{self.student.name} → {self.sport.sport_name}"


# ----------------------------
# Team Models (migration 0021)
# ----------------------------
class Team(models.Model):
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='teams', null=True, blank=True)
    team_name = models.CharField(max_length=100)
    captain = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='captained_teams', null=True, blank=True)
    status = models.CharField(max_length=20, default='pending', choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')])
    player_list = models.TextField(blank=True, null=True, help_text="Enter player names separated by commas")
    contact_details = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.team_name

    @property
    def total_members(self):
        # We'll use a default or a sport-specific value if available.
        # For now, let's assume sport.max_participants is the team size limit.
        return self.sport.max_participants if self.sport else 11

    @property
    def participant_count(self):
        # Use a set of student IDs to ensure we only count unique registered students
        student_ids = set(self.members.values_list('student_id', flat=True))
        if self.captain_id:
            student_ids.add(self.captain_id)
            
        count = len(student_ids)
        
        # Add custom players from the player_list
        if self.player_list:
            custom_players = [p.strip() for p in self.player_list.split(',') if p.strip()]
            count += len(custom_players)
            
        print(f"DEBUG MODEL: Team {self.team_name} count calculated: {count}")
        return count

    @property
    def is_full(self):
        return self.get_member_count >= self.total_members


class TeamMember(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='members')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='team_memberships')

    class Meta:
        unique_together = ('team', 'student')

    def __str__(self):
        return f"{self.student.name} in {self.team.team_name}"


# ----------------------------
# Match Model
# ----------------------------
class Match(models.Model):
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='matches')
    team1 = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='matches_as_team1', null=True, blank=True)
    team2 = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='matches_as_team2', null=True, blank=True)
    winner = models.ForeignKey(Team, on_delete=models.SET_NULL, related_name='matches_won', null=True, blank=True)
    
    round_number = models.IntegerField()
    match_number = models.IntegerField()  # Position in the round
    next_match = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='previous_matches')
    
    match_time = models.DateTimeField(null=True, blank=True)
    venue = models.CharField(max_length=255, null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['round_number', 'match_number']
        unique_together = ('sport', 'round_number', 'match_number')

    def __str__(self):
        t1 = self.team1.team_name if self.team1 else "TBD"
        t2 = self.team2.team_name if self.team2 else "TBD"
        return f"Round {self.round_number} - Match {self.match_number}: {t1} vs {t2}"
