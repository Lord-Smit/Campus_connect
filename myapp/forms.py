from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student
from .models import Faculty

class StudentSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)  # new email field
    college = forms.CharField(max_length=100, required=True)
    course = forms.CharField(max_length=100, required=True)
    roll_no = forms.CharField(max_length=20, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'college', 'course', 'roll_no']

    def save(self, commit=True):
        # Save login info in auth_user including email
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']  # ensure email is saved
        if commit:
            user.save()
            # Save extra info in Student table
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
    department = forms.CharField(max_length=100, required=True)

    class Meta:
        model = Faculty
        fields = ['department']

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
        if commit:
            faculty.save()
        return faculty