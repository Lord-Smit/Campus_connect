from django.shortcuts import render, redirect
from django.db.models import Count
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.utils import timezone

from .forms import StudentSignupForm, FacultySignupForm, FacultyEditForm, EventForm, ClubForm, ClubRequestForm, InternshipForm, InternshipRegistrationForm, StudentProfileForm, FacultyProfileForm, ReportForm, StudyMaterialForm
from .models import Student, Faculty, AdminProfile, Event, Club, ClubRequest, Internship, InternshipRegistration, StudentEventRegistration, StudyMaterial, Report
from django.utils import timezone 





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
            try:
                faculty = form.save()
                faculty.created_by = request.user
                faculty.save()
                messages.success(request, "Faculty added successfully!")
                return redirect('add_faculty')
            except Exception as e:
                messages.error(request, f"Error creating faculty: {str(e)}")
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

@login_required
def club(request):
    # Fetch all clubs from database with member count
    clubs = Club.objects.annotate(member_count=Count('join_requests'))
    try:
        student = Student.objects.get(user=request.user)
        joined_clubs = ClubRequest.objects.filter(student=student, club__isnull=False, status='approved').values_list('club_id', flat=True)
        requested_clubs = ClubRequest.objects.filter(student=student, club__isnull=False, status='pending').values_list('club_id', flat=True)
    except Student.DoesNotExist:
        student = None
        joined_clubs = []
        requested_clubs = []
    show_popup = request.session.pop('show_club_request_popup', False)
    return render(request, 'students/club.html', {'clubs': clubs, 'student': student, 'joined_clubs': joined_clubs, 'requested_clubs': requested_clubs, 'show_popup': show_popup})

def  events(request):
    # Fetch all events from database
    events = Event.objects.all().order_by('event_date')
    return render(request, 'students/events.html', {'events': events})

@login_required
def event_detail(request, event_id):
    try:
        event = Event.objects.get(id=event_id)
    except Event.DoesNotExist:
        messages.error(request, "Event not found.")
        return redirect('events')
    
    is_registered = False
    try:
        student = Student.objects.get(user=request.user)
        is_registered = StudentEventRegistration.objects.filter(student=student, event=event).exists()
    except Student.DoesNotExist:
        pass
        
    return render(request, 'students/event_detail.html', {'event': event, 'is_registered': is_registered})

@login_required
def join_club(request, club_id):
    if request.method == 'POST':
        try:
            student = Student.objects.get(user=request.user)
        except Student.DoesNotExist:
            messages.error(request, "Student profile not found. Please complete your profile first.")
            return redirect('profile')

        try:
            club = Club.objects.get(id=club_id)
        except Club.DoesNotExist:
            messages.error(request, "Club not found.")
            return redirect('club')

        # Check if already joined
        if ClubRequest.objects.filter(student=student, club=club, status='approved').exists():
            messages.warning(request, "You are already a member of this club.")
        else:
            try:
                ClubRequest.objects.create(student=student, club=club, status='approved')
                messages.success(request, f"You have successfully joined {club.name}!")
            except Exception as e:
                messages.error(request, f"Join failed: {str(e)}")
        
        return redirect(reverse('club'))
    else:
        return redirect('club')

@login_required
def register_event(request, event_id):
    if request.method == 'POST':
        try:
            student = Student.objects.get(user=request.user)
        except Student.DoesNotExist:
            messages.error(request, "Student profile not found. Please complete your profile first.")
            return redirect('profile')

        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            messages.error(request, "Event not found.")
            return redirect('events')

        # Check if already registered
        if StudentEventRegistration.objects.filter(student=student, event=event).exists():
            messages.warning(request, "You have already registered for this event.")
        else:
            try:
                StudentEventRegistration.objects.create(student=student, event=event)
                messages.success(request, f"Successfully registered for {event.event_name}!")
            except Exception as e:
                messages.error(request, f"Registration failed: {str(e)}")
        
        return redirect('event_detail', event_id=event.id)
    else:
        return redirect('event_detail', event_id=event_id)

@login_required
def student_dash(request):
    try:
        student = Student.objects.get(user=request.user)
        # Get all internship registrations for this student
        registered_internships = InternshipRegistration.objects.filter(student=student).select_related('internship').order_by('-registered_at')
        
        # Get all event registrations for this student
        registered_events = StudentEventRegistration.objects.filter(student=student).select_related('event').order_by('-timestamp')
    except Student.DoesNotExist:
        student = None
        registered_internships = []
        registered_events = []
    
    return render(request, 'students/student_dash.html', {
        'registered_internships': registered_internships, 
        'registered_events': registered_events,
        'student': student
    })

def  internships(request):
    # Fetch all active internships (deadline not passed)
    from django.utils import timezone
    internships = Internship.objects.filter(deadline__gte=timezone.now().date()).order_by('deadline')
    return render(request, 'students/internships.html', {'internships': internships})

@login_required
def profile(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        student = None
    
    return render(request, 'students/profile.html', {'student': student})


@login_required
def edit_profile(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudentProfileForm(instance=student)
    
    return render(request, 'students/edit_profile.html', {'form': form, 'student': student})


@login_required
def request_club(request):
    """Student view to request a new club"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')
    
    if request.method == 'POST':
        form = ClubRequestForm(request.POST)
        if form.is_valid():
            club_request = form.save(commit=False)
            club_request.student = student
            club_request.save()
            request.session['show_club_request_popup'] = True
            return redirect('club')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ClubRequestForm()
    
    return render(request, 'students/request_club.html', {'form': form}) 


@login_required
def student_report(request):
    """Student view to submit issue reports"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')
    
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter_type = 'student'
            report.student = student
            report.save()
            messages.success(request, "Thank you for your report! Our administrative team has been notified.")
            return redirect('student_report')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ReportForm()
    
    return render(request, 'students/report.html', {'form': form})
 

#faculty views

@login_required
def f_dash(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        faculty = None
        
    # Calculate Profile Completeness
    completeness = 0
    if faculty:
        # Define fields to check for completeness
        # Basic fields (always present): name, faculty_id, department, designation (4)
        # Detailed fields: phone, office_location, qualification, specialization, experience_years, linkedin_url, dob, gender, profile_picture_url (9)
        # Total = 13 (approx)
        
        # Let's count non-empty fields
        fields_to_check = [
            'name', 'faculty_id', 'department', 'designation',
            'phone', 'office_location', 'qualification', 'specialization', 
            'experience_years', 'linkedin_url', 'dob', 'gender', 'profile_picture_url'
        ]
        
        filled_count = 0
        for field in fields_to_check:
            val = getattr(faculty, field, None)
            if val:
                filled_count += 1
        
        if len(fields_to_check) > 0:
            completeness = int((filled_count / len(fields_to_check)) * 100)

    # Fetch Recent Activities (Posted by this faculty)
    if faculty:
        recent_internships = Internship.objects.filter(faculty=faculty).order_by('-created_at')[:3]
        recent_events = Event.objects.filter(created_by=faculty).order_by('-event_date')[:3]
        # StudyMaterial doesn't have a timestamp, just showing recent IDs
        recent_materials = StudyMaterial.objects.filter(faculty=faculty).order_by('-id')[:3]
        
        # Counts for stats
        internship_count = Internship.objects.filter(faculty=faculty).count()
        event_count = Event.objects.filter(created_by=faculty).count()
        club_count = Club.objects.filter(created_by=faculty).count()
        material_count = StudyMaterial.objects.filter(faculty=faculty).count()
    else:
        recent_internships = []
        recent_events = []
        recent_materials = []
        internship_count = 0
        event_count = 0
        club_count = 0
        material_count = 0

    context = {
        'faculty': faculty,
        'profile_completeness': completeness,
        'recent_internships': recent_internships,
        'recent_events': recent_events,
        'recent_materials': recent_materials,
        'internship_count': internship_count,
        'event_count': event_count,
        'club_count': club_count,
        'material_count': material_count,
    }

    return render(request, 'faculty/f_dashboard.html', context)


def  f_club(request):
    return render(request , 'faculty/f_clubs.html')

@login_required
def f_add_club(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        faculty = None

    if request.method == "POST":
        form = ClubForm(request.POST)
        if form.is_valid():
            club = form.save(commit=False)
            club.created_by = faculty
            club.save()
            messages.success(request, "Club added successfully!")
            return redirect("faculty_list_club")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ClubForm()

    return render(request, 'faculty/f_add_clubs.html', {'form': form})

def  f_list_club(request):
    clubs = Club.objects.all()
    return render(request , 'faculty/f_list_clubs.html', {'clubs': clubs})

@login_required
def f_add_event(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        faculty = None

    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = faculty
            event.save()
            messages.success(request, "Event added successfully!")
            return redirect("faculty_list_event")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EventForm()

    return render(request, 'faculty/f_add_events.html', {'form': form})


@login_required
def  f_list_event(request):
    events = Event.objects.annotate(registration_count=Count('student_registrations')).order_by('-event_date')
    return render(request , 'faculty/f_list_events.html', {'events': events})

def  f_event(request):
    return render(request , 'faculty/f_events.html')

def  f_intern(request):
    return render(request , 'faculty/f_internships.html')

@login_required
def f_add_intern(request):
    if request.method == "POST":
        # Only check faculty existence when submitting
        try:
            faculty = Faculty.objects.get(user=request.user)
        except Faculty.DoesNotExist:
            messages.error(request, "Faculty profile not found. Please contact admin.")
            return redirect("faculty_dash")
        
        form = InternshipForm(request.POST)
        if form.is_valid():
            # Additional validation: check if deadline is not in the past
            deadline = form.cleaned_data.get('deadline')
            if deadline and deadline < timezone.now().date():
                form.add_error('deadline', 'Deadline cannot be in the past.')
            else:
                internship = form.save(commit=False)
                internship.faculty = faculty
                internship.save()
                messages.success(request, "Internship added successfully!")
                return redirect("faculty_list_internship")
        
        if form.errors:
            messages.error(request, "Please correct the errors below.")
    else:
        form = InternshipForm()

    return render(request, 'faculty/f_add_internship.html', {'form': form})

@login_required
def f_list_intern(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
        # Show all internships available for students, with annotations
        internships = Internship.objects.select_related('faculty').prefetch_related('student_registrations').order_by('-created_at')
    except Faculty.DoesNotExist:
        internships = []
    
    context = {
        'internships': internships,
        'today': timezone.now().date()
    }
    return render(request, 'faculty/f_list_internship.html', context)

def  f_smaterial(request):
    return render(request , 'faculty/f_smaterial.html')

@login_required
def f_add_smaterial(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')

    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.faculty = faculty
            material.save()
            messages.success(request, "Study Material added successfully!")
            return redirect('faculty_list_study_material')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudyMaterialForm()
    
    return render(request, 'faculty/f_add_smaterial.html', {'form': form})

@login_required
def f_list_smaterial(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
        # Show materials added by this faculty
        materials = StudyMaterial.objects.filter(faculty=faculty).order_by('-created_at')
    except Faculty.DoesNotExist:
        materials = []
    
    return render(request, 'faculty/f_list_smaterial.html', {'materials': materials})

@login_required
def delete_smaterial(request, material_id):
    if request.method == 'POST':
        try:
            material = StudyMaterial.objects.get(id=material_id)
            # Ensure only owner can delete
            if material.faculty.user != request.user:
                messages.error(request, "You are not authorized to delete this material.")
            else:
                material.delete()
                messages.success(request, "Study Material deleted successfully.")
        except StudyMaterial.DoesNotExist:
            messages.error(request, "Material not found.")
    
    return redirect('faculty_list_study_material')

@login_required
def edit_smaterial(request, material_id):
    try:
        material = StudyMaterial.objects.get(id=material_id)
        if material.faculty.user != request.user:
            messages.error(request, "Permission denied.")
            return redirect('faculty_list_study_material')
    except StudyMaterial.DoesNotExist:
        messages.error(request, "Material not found.")
        return redirect('faculty_list_study_material')

    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, "Study Material updated successfully.")
            return redirect('faculty_list_study_material')
    else:
        form = StudyMaterialForm(instance=material)
    
    return render(request, 'faculty/f_add_smaterial.html', {'form': form, 'edit': True})

@login_required
def f_profile(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        faculty = None

    return render(request, 'faculty/f_profile.html', {'faculty': faculty})

@login_required
def f_report(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter_type = 'faculty'
            report.faculty = faculty
            report.save()
            messages.success(request, "Thank you for your report! Our administrative team has been notified.")
            return redirect('faculty_report')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ReportForm()
    
    return render(request, 'faculty/f_report.html', {'form': form})

@login_required
def faculty_edit_profile(request):
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_profile')

    if request.method == 'POST':
        form = FacultyProfileForm(request.POST, instance=faculty)
        if form.is_valid():
            form.save()
            # Check if all required fields are filled
            required_fields = ['phone', 'office_location', 'qualification', 'specialization', 'experience_years', 'gender', 'dob']
            all_filled = all(getattr(faculty, field) for field in required_fields)
            if all_filled:
                faculty.profile_completed = True
                faculty.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('faculty_profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FacultyProfileForm(instance=faculty)

    return render(request, 'faculty/f_edit_profile.html', {'form': form, 'faculty': faculty})
@login_required
def view_report(request, report_id):
    """View report details"""
    try:
        report = Report.objects.select_related('student', 'faculty').get(id=report_id)
        return render(request, 'admin/view_report.html', {'report': report})
    except Report.DoesNotExist:
        messages.error(request, "Report not found.")
        return redirect('admin_report')

@login_required
def edit_report(request, report_id):
    """Edit report status"""
    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        messages.error(request, "Report not found.")
        return redirect('admin_report')

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Report.STATUS_CHOICES):
            report.status = new_status
            report.resolved_at = timezone.now() if new_status == 'resolved' else None
            report.save()
            messages.success(request, "Report status updated successfully!")
            return redirect('admin_report')
        else:
            messages.error(request, "Invalid status selected.")
    
    return render(request, 'admin/edit_report.html', {'report': report, 'status_choices': Report.STATUS_CHOICES})


#Admin pannel

def  a_dash(request):
    return render(request , 'admin/a_dashboard.html')

@login_required
def a_add_intern(request):
    """Admin view to add an internship"""
    if request.method == "POST":
        form = InternshipForm(request.POST)
        if form.is_valid():
            # Check deadline
            deadline = form.cleaned_data.get('deadline')
            if deadline and deadline < timezone.now().date():
                form.add_error('deadline', 'Deadline cannot be in the past.')
            else:
                internship = form.save(commit=False)
                # No faculty assignment for admin created internships
                internship.save()
                messages.success(request, "Internship added successfully!")
                return redirect("admin_internship")
        
        if form.errors:
            messages.error(request, "Please correct the errors below.")
    else:
        form = InternshipForm()

    return render(request, 'admin/a_add_internship.html', {'form': form})

@login_required
def view_internship(request, internship_id):
    """View internship details"""
    try:
        internship = Internship.objects.select_related('faculty').get(id=internship_id)
        return render(request, 'admin/view_internship.html', {'internship': internship})
    except Internship.DoesNotExist:
        messages.error(request, "Internship not found.")
        return redirect('admin_internship')

@login_required
def delete_internship(request, internship_id):
    """Delete an internship"""
    if request.method == 'POST':
        try:
            internship = Internship.objects.get(id=internship_id)
            internship.delete()
            messages.success(request, "Internship deleted successfully.")
        except Internship.DoesNotExist:
            messages.error(request, "Internship not found.")
        except Exception as e:
            messages.error(request, f"Error deleting internship: {str(e)}")
            
    return redirect('admin_internship')

def a_intern(request):
    # Fetch all internships from database, ordered by latest
    internships = Internship.objects.select_related('faculty').all().order_by('-created_at')
    return render(request , 'admin/a_internship.html', {'internships': internships})

def  a_club(request):
    clubs = Club.objects.all()
    return render(request , 'admin/a_club.html', {'clubs': clubs})

def  a_event(request):
    events = Event.objects.annotate(registration_count=Count('student_registrations')).order_by('-event_date')
    return render(request , 'admin/a_event.html', {'events': events})

def  a_faculty(request):
    return render(request , 'admin/a_faculty.html')

def  a_add_faculty(request):
    return render(request , 'admin/a_add_faculty.html')

def  a_list_faculty(request):
    # Fetch all faculty from the database
    faculties = Faculty.objects.all()
    return render(request , 'admin/a_list_faculty.html', {'faculties': faculties})

def delete_faculty(request, faculty_id):
    """Delete a faculty member and their associated user account"""
    if request.method == 'POST':
        try:
            # Get the faculty object
            faculty = Faculty.objects.get(id=faculty_id)
            faculty_name = faculty.name
            
            # Get the associated user if exists
            user = faculty.user
            
            # Delete the faculty record
            faculty.delete()
            
            # Delete the associated user account if it exists
            if user:
                user.delete()
            
            messages.success(request, f"Faculty '{faculty_name}' has been successfully deleted.")
        except Faculty.DoesNotExist:
            messages.error(request, "Faculty not found.")
        except Exception as e:
            messages.error(request, f"Error deleting faculty: {str(e)}")
    
    return redirect('admin_list_faculty')


def edit_faculty(request, faculty_id):
    """Edit faculty details"""
    try:
        faculty = Faculty.objects.get(id=faculty_id)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty not found.")
        return redirect('admin_list_faculty')

    if request.method == 'POST':
        form = FacultyEditForm(request.POST, instance=faculty)
        if form.is_valid():
            form.save()
            messages.success(request, "Faculty details updated successfully!")
            return redirect('admin_list_faculty')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = FacultyEditForm(instance=faculty)
    
    return render(request, 'admin/edit-faculty.html', {'form': form, 'faculty': faculty})


def a_approval(request):
    # Fetch all pending club requests
    club_requests = ClubRequest.objects.filter(status='pending').order_by('-created_at')
    return render(request, 'admin/a_approval.html', {'club_requests': club_requests})

def  a_approvedapp(request):
    return render(request , 'admin/a_approvedapp.html')

def  a_pendingapp(request):
    return render(request , 'admin/a_pendingapp.html')

@login_required
def a_report(request):
    # Fetch all reports from database, ordered by most recent
    reports = Report.objects.select_related('student', 'faculty').all()
    
    # Count reports by status
    pending_count = reports.filter(status='pending').count()
    resolved_count = reports.filter(status='resolved').count()
    in_progress_count = reports.filter(status='in_progress').count()
    
    context = {
        'reports': reports,
        'pending_count': pending_count,
        'resolved_count': resolved_count,
        'in_progress_count': in_progress_count,
    }
    
    return render(request, 'admin/a_report.html', context)


def approve_club_request(request, request_id):
    """Admin view to approve a club request"""
    if request.method == 'POST':
        try:
            club_request = ClubRequest.objects.get(id=request_id)
            
            # Create the club from the request
            club = Club.objects.create(
                name=club_request.club_name,
                club_leader=club_request.club_leader,
                description=club_request.description,
                department=club_request.department,
                status='active'
            )
            
            # Update the request status
            club_request.status = 'approved'
            club_request.reviewed_at = timezone.now()
            club_request.save()
            
            messages.success(request, f"Club '{club.name}' has been approved and created!")
        except ClubRequest.DoesNotExist:
            messages.error(request, "Club request not found.")
        except Exception as e:
            messages.error(request, f"Error approving club: {str(e)}")
    
    return redirect('admin_approval')


def reject_club_request(request, request_id):
    """Admin view to reject a club request"""
    if request.method == 'POST':
        try:
            club_request = ClubRequest.objects.get(id=request_id)
            club_request.status = 'rejected'
            club_request.reviewed_at = timezone.now()
            club_request.save()
            
            messages.success(request, f"Club request for '{club_request.club_name}' has been rejected.")
        except ClubRequest.DoesNotExist:
            messages.error(request, "Club request not found.")
        except Exception as e:
            messages.error(request, f"Error rejecting club: {str(e)}")
    
    return redirect('admin_approval')


@login_required
def register_internship(request, internship_id):
    """Student view to register for an internship"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')
    
    try:
        internship = Internship.objects.get(id=internship_id)
    except Internship.DoesNotExist:
        messages.error(request, "Internship not found.")
        return redirect('internships')
    
    # Check if student already registered
    if InternshipRegistration.objects.filter(student=student, internship=internship).exists():
        messages.warning(request, "You have already registered for this internship.")
        return redirect('internships')
    
    if request.method == 'POST':
        form = InternshipRegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.student = student
            registration.internship = internship
            registration.save()
            messages.success(request, f"Successfully registered for {internship.title}!")
            return redirect('internships')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        # Pre-fill email and phone from student profile if available
        initial_data = {}
        if student.phone:
            initial_data['phone'] = student.phone
        if student.user.email:
            initial_data['email'] = student.user.email
        form = InternshipRegistrationForm(initial=initial_data)
    
    return render(request, 'students/register_internship.html', {'form': form, 'internship': internship})


@login_required
def delete_report(request, report_id):
    """Delete a report"""
    if request.method == 'POST':
        try:
            report = Report.objects.get(id=report_id)
            report.delete()
            messages.success(request, "Report has been successfully deleted.")
        except Report.DoesNotExist:
            messages.error(request, "Report not found.")
        except Exception as e:
            messages.error(request, f"Error deleting report: {str(e)}")
            
    return redirect('admin_report')







  