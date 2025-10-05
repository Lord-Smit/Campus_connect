from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .forms import FacultySignupForm
from .forms import StudentSignupForm
from .models import Student, Faculty, AdminProfile
from django.contrib.auth import logout 





# Create your views here.

# signup view  

def student_signup(request):
    if request.method == 'POST':
        form = StudentSignupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student account created successfully! Please log in.")
            return redirect('login')  # replace with your login url
    else:
        form = StudentSignupForm()
    return render(request, 'signup.html', {'form': form})


def add_faculty(request):
    # Optional: allow only staff users
    if not request.user.is_staff:
        messages.error(request, "You are not allowed to add faculty.")
        return redirect('dashboard')  # replace with your dashboard url

    if request.method == 'POST':
        form = FacultySignupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Faculty added successfully!")
            return redirect('add_faculty')
    else:
        form = FacultySignupForm()
    return render(request, 'admin/add-faculty.html', {'form': form})
# login system view 

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Hardcoded admin credentials
        if username == 'adminuser' and password == 'adminpassword':
            user = authenticate(request, username=username, password=password)
            if user is None:
                # Create the admin if it doesn't exist
                user = User.objects.create_user(username='adminuser', password='adminpassword', is_staff=True)
            login(request, user)
            return redirect('a_dash')  # redirect to your admin dashboard

        # Normal authentication for students and faculty
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Role-based redirection
            if Student.objects.filter(user=user).exists():
                return redirect('student_dash')

            elif Faculty.objects.filter(user=user).exists():
                return redirect('faculty_dash')

            else:
                messages.error(request, "User type not recognized!")
                logout(request)
                return redirect('login')

        else:
            messages.error(request, "Invalid username or password!")
            return redirect('login')

    return render(request, 'login.html')

# logout view 

def user_logout(request):
    logout(request)
    return redirect('login')


# student views 


def  index(request):
    return render(request , 'students/index.html')

def  admin(request):
    return render(request , 'admin.html')

def  club(request):
    return render(request , 'students/club.html')

def  events(request):
    return render(request , 'students/events.html')

def  student_dash(request):
    return render(request , 'students/student_dash.html')

def  internships(request):
    return render(request , 'students/internships.html')

def  profile(request):
    return render(request , 'students/profile.html') 

#faculty views

def  f_dash(request):
    return render(request , 'faculty/f_dashboard.html')

def  f_club(request):
    return render(request , 'faculty/f_clubs.html')

def  f_add_club(request):
    return render(request , 'faculty/f_add_clubs.html')

def  f_list_club(request):
    return render(request , 'faculty/f_list_clubs.html')

def  f_add_event(request):
    return render(request , 'faculty/f_add_events.html')

def  f_list_event(request):
    return render(request , 'faculty/f_list_events.html')

def  f_event(request):
    return render(request , 'faculty/f_events.html')

def  f_intern(request):
    return render(request , 'faculty/f_internships.html')

def  f_add_intern(request):
    return render(request , 'faculty/f_add_internship.html')

def  f_list_intern(request):
    return render(request , 'faculty/f_list_internship.html')

def  f_smaterial(request):
    return render(request , 'faculty/f_smaterial.html')

def  f_add_smaterial(request):
    return render(request , 'faculty/f_add_smaterial.html')

def  f_list_smaterial(request):
    return render(request , 'faculty/f_list_smaterial.html')

def  f_profile(request):
    return render(request , 'faculty/f_profile.html')

def  f_report(request):
    return render(request , 'faculty/f_report.html')

#Admin pannel

def  a_dash(request):
    return render(request , 'admin/a_dashboard.html')

def  a_intern(request):
    return render(request , 'admin/a_internship.html')

def  a_club(request):
    return render(request , 'admin/a_club.html')

def  a_event(request):
    return render(request , 'admin/a_event.html')

def  a_faculty(request):
    return render(request , 'admin/a_faculty.html')

def  a_add_faculty(request):
    return render(request , 'admin/a_add_faculty.html')

def  a_list_faculty(request):
    return render(request , 'admin/a_list_faculty.html')

def  a_approval(request):
    return render(request , 'admin/a_approval.html')

def  a_approvedapp(request):
    return render(request , 'admin/a_approvedapp.html')

def  a_pendingapp(request):
    return render(request , 'admin/a_pendingapp.html')

def  a_report(request):
    return render(request , 'admin/a_report.html')






  