from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student, Faculty, Event, Club, ClubRequest, Internship, InternshipRegistration, Report, StudyMaterial, SportsWeek, Sport


class StudentSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    college = forms.CharField(max_length=100, required=True)
    course = forms.CharField(max_length=100, required=True)
    roll_no = forms.CharField(max_length=20, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'college', 'course', 'roll_no']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Student.objects.create(
                user=user,
                college=self.cleaned_data['college'],
                course=self.cleaned_data['course'],
                roll_no=self.cleaned_data['roll_no']
            )
        return user

    
class FacultySignupForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput)
    name = forms.CharField(max_length=100, required=True)
    faculty_id = forms.CharField(max_length=20, required=True)
    department = forms.CharField(max_length=100, required=True)
    designation = forms.CharField(max_length=100, required=True)
    date_of_joining = forms.DateField(
        required=True, 
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = Faculty
        fields = ['name', 'faculty_id', 'department', 'designation', 'date_of_joining']

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            is_staff=True
        )
        faculty = super().save(commit=False)
        faculty.user = user
        faculty.role = 'faculty'
        faculty.profile_completed = False  # New faculty need to complete profile
        if commit:
            faculty.save()
        return faculty


class FacultyEditForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = Faculty
        fields = ['name', 'faculty_id', 'department', 'designation', 'date_of_joining']
        widgets = {
             'date_of_joining': forms.DateInput(attrs={'type': 'date'}),
        }
        
    def __init__(self, *args, **kwargs):
        super(FacultyEditForm, self).__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        faculty = super(FacultyEditForm, self).save(commit=False)
        if commit:
            faculty.save()
            if faculty.user:
                faculty.user.email = self.cleaned_data['email']
                faculty.user.save()
        return faculty


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['event_name', 'event_date', 'event_time', 'event_venue', 'event_description']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}),
            'event_time': forms.TimeInput(attrs={'type': 'time'}),
            'event_description': forms.Textarea(attrs={'rows': 4}),
        }


class ClubForm(forms.ModelForm):
    class Meta:
        model = Club
        fields = ['name', 'club_leader', 'description', 'department']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class ClubRequestForm(forms.ModelForm):
    class Meta:
        model = ClubRequest
        fields = ['club_name', 'club_leader', 'description', 'department', 'reason']
        labels = {
            'club_name': 'Club Name',
            'club_leader': 'Proposed Club Leader',
            'description': 'Club Description',
            'department': 'Associated Department',
            'reason': 'Why do you want to start this club?',
        }
        widgets = {
            'club_name': forms.TextInput(attrs={
                'placeholder': 'e.g., AI & Robotics Club',
                'class': 'form-control'
            }),
            'club_leader': forms.TextInput(attrs={
                'placeholder': 'Full name of the proposed leader',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe what this club will do, its goals, and activities...',
                'class': 'form-control'
            }),
            'department': forms.TextInput(attrs={
                'placeholder': 'e.g., Computer Science, Arts, General',
                'class': 'form-control'
            }),
            'reason': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Explain why this club is needed and how it will benefit students...',
                'class': 'form-control'
            }),
        }


class InternshipForm(forms.ModelForm):
    class Meta:
        model = Internship
        fields = ['title', 'company_name', 'description', 'duration', 'location', 'stipend', 'skills_required', 'deadline']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'skills_required': forms.Textarea(attrs={'rows': 3, 'placeholder': 'e.g., Python, Django, React, etc.'}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Software Development Intern'}),
            'company_name': forms.TextInput(attrs={'placeholder': 'e.g., Tech Corp Solutions'}),
            'duration': forms.TextInput(attrs={'placeholder': 'e.g., 3-6 months'}),
            'location': forms.TextInput(attrs={'placeholder': 'e.g., Remote, Bangalore, Hybrid'}),
            'stipend': forms.TextInput(attrs={'placeholder': 'e.g., ₹15,000/month (optional)'}),
        }


class InternshipRegistrationForm(forms.ModelForm):
    class Meta:
        model = InternshipRegistration
        fields = ['phone', 'email', 'cover_letter', 'additional_notes']
        labels = {
            'phone': 'Phone Number',
            'email': 'Email Address',
            'cover_letter': 'Why are you interested in this internship?',
            'additional_notes': 'Additional Notes (Optional)',
        }
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': 'Your contact number',
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Your email address',
                'class': 'form-control'
            }),
            'cover_letter': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Tell us why you\'re a good fit for this internship...',
                'class': 'form-control'
            }),
            'additional_notes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Any additional information you\'d like to share...',
                'class': 'form-control'
            }),
        }


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_no', 'course', 'department', 'year', 'semester', 'college', 
                  'phone', 'dob', 'gender', 'address', 'parent_name', 'parent_contact', 
                  'admission_date', 'profile_picture_url']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
            'roll_no': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., CS2023001'}),
            'course': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., B.Tech'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Computer Science'}),
            'year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 3rd Year'}),
            'semester': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 6th Semester'}),
            'college': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'College name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 1234567890'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Full address'}),
            'parent_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Parent/Guardian name'}),
            'parent_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'admission_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'profile_picture_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/photo.jpg'}),
        }
        labels = {
            'name': 'Full Name',
            'roll_no': 'Roll Number',
            'course': 'Course',
            'department': 'Department',
            'year': 'Year',
            'semester': 'Semester',
            'college': 'College',
            'phone': 'Phone Number',
            'dob': 'Date of Birth',
            'gender': 'Gender',
            'address': 'Address',
            'parent_name': 'Parent/Guardian Name',
            'parent_contact': 'Parent/Guardian Contact',
            'admission_date': 'Date of Admission',
            'profile_picture_url': 'Profile Picture URL (Optional)',
        }


class FacultyProfileForm(forms.ModelForm):
    class Meta:
        model = Faculty
        fields = ['phone', 'office_location', 'qualification', 'specialization', 'experience_years',
                  'gender', 'dob', 'linkedin_url', 'profile_picture_url', 'profile_picture']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'office_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Room 101, Block A'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Ph.D. in Computer Science'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Machine Learning, Web Development'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 5'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'linkedin_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://linkedin.com/in/yourprofile (optional)', 'required': False}),
            'profile_picture_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/photo.jpg (optional)', 'required': False}),
            'profile_picture': forms.ClearableFileInput(attrs={'class': 'form-control', 'required': False}),
        }
        labels = {
            'phone': 'Phone Number',
            'office_location': 'Office/Cabin Location',
            'qualification': 'Qualification',
            'specialization': 'Specialization/Area of Expertise',
            'experience_years': 'Experience (Years)',
            'gender': 'Gender',
            'dob': 'Date of Birth',
            'linkedin_url': 'LinkedIn Profile URL (Optional)',
            'profile_picture_url': 'Profile Picture URL (Optional)',
            'profile_picture': 'Upload Profile Photo',
        }


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['category', 'title', 'description']
        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Brief summary of the issue',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Please describe what happened, steps to reproduce, etc.',
                'required': True
            }),
        }
        labels = {
            'category': 'Issue Type',
            'title': 'Subject',
            'description': 'Detailed Description',
        }


class StudyMaterialForm(forms.ModelForm):
    class Meta:
        model = StudyMaterial
        fields = ['title', 'department', 'file', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter title'}),
            'department': forms.Select(attrs={'class': 'form-control'}),  # Changed to Select for dropdown
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter description'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'file': 'Upload File',
            'department': 'Department'
        }


class SportsWeekForm(forms.ModelForm):
    class Meta:
        model = SportsWeek
        fields = ['event_name', 'description', 'start_date', 'end_date', 'status']
        widgets = {
            'event_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Annual Sports Week 2026'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the sports week...'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'event_name': 'Event Name',
            'description': 'Description (Optional)',
            'start_date': 'Start Date',
            'end_date': 'End Date',
            'status': 'Status',
        }


class SportForm(forms.ModelForm):
    class Meta:
        model = Sport
        fields = ['sport_name', 'sport_type', 'tournament_type', 'rules', 'max_participants', 'registration_deadline']
        widgets = {
            'sport_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Cricket, Football'}),
            'sport_type': forms.Select(attrs={'class': 'form-control'}),
            'tournament_type': forms.Select(attrs={'class': 'form-control'}),
            'rules': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter rules and regulations...'}),
            'max_participants': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 20'}),
            'registration_deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }
        labels = {
            'sport_name': 'Sport Name',
            'sport_type': 'Sport Type',
            'rules': 'Rules & Regulations',
            'max_participants': 'Max Participants',
            'registration_deadline': 'Registration Deadline',
        }


class MatchResultForm(forms.Form):
    winner = forms.ModelChoiceField(queryset=None, widget=forms.Select(attrs={'class': 'form-control'}))
    is_completed = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))

    def __init__(self, *args, **kwargs):
        match = kwargs.pop('match', None)
        super().__init__(*args, **kwargs)
        if match:
            from .models import Team
            teams = Team.objects.filter(id__in=[match.team1_id, match.team2_id])
            self.fields['winner'].queryset = teams
            self.fields['winner'].empty_label = "Select Winner"