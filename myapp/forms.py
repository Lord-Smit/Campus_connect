from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student, Faculty, Event, Club, ClubRequest, Internship, InternshipRegistration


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
    date_of_joining = forms.DateField(required=True)

    class Meta:
        model = Faculty
        fields = ['name', 'faculty_id', 'department', 'designation', 'date_of_joining']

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
                  'gender', 'dob', 'linkedin_url', 'profile_picture_url']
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
        }