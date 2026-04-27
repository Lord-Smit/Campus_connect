from django.shortcuts import render, redirect
from django.db.models import Count
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .forms import StudentSignupForm, FacultySignupForm, FacultyEditForm, EventForm, ClubForm, ClubRequestForm, InternshipForm, InternshipRegistrationForm, StudentProfileForm, FacultyProfileForm, ReportForm, StudyMaterialForm, SportsWeekForm, SportForm, MatchResultForm
from .models import Student, Faculty, AdminProfile, Event, Club, ClubRequest, Internship, InternshipRegistration, StudentEventRegistration, StudyMaterial, Report, SportsWeek, Sport, SportRegistration, Team, TeamMember, Match
from . import tournament_logic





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

def  club(request):
    # Fetch all clubs from database
    clubs = Club.objects.all()
    return render(request, 'students/club.html', {'clubs': clubs})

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
def register_event(request, event_id):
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
        StudentEventRegistration.objects.create(student=student, event=event)
        messages.success(request, f"Successfully registered for {event.event_name}!")
    
    return redirect('event_detail', event_id=event.id)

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
            messages.success(request, "Your club request has been submitted successfully! We'll review it soon.")
            return redirect('club')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ClubRequestForm()
    
    return render(request, 'students/request_club.html', {'form': form}) 


@login_required
def student_study_material(request):
    """View to list and filter study materials for students"""
    selected_dept = request.GET.get('department', 'All')
    
    # Get all materials or filter by department
    if selected_dept and selected_dept != 'All':
        materials = StudyMaterial.objects.filter(department=selected_dept).select_related('faculty').order_by('-created_at')
    else:
        materials = StudyMaterial.objects.all().select_related('faculty').order_by('-created_at')
    
    # Get unique departments from our choices for the filter
    from .models import DEPARTMENT_CHOICES
    
    return render(request, 'students/s_study_material.html', {
        'materials': materials,
        'departments': [dept[0] for dept in DEPARTMENT_CHOICES],
        'selected_dept': selected_dept
    })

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
        form = FacultyProfileForm(request.POST, request.FILES, instance=faculty)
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


# ===================================================
# FACULTY – Sports Week Views
# ===================================================

@login_required
def f_sports_week(request):
    """Sports Week management dashboard for faculty"""
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')

    total_sports_weeks = SportsWeek.objects.filter(created_by=faculty).count()
    active_sports = Sport.objects.filter(sports_week__created_by=faculty, sports_week__status='active').count()
    total_registrations = SportRegistration.objects.filter(sport__sports_week__created_by=faculty).count()

    from datetime import timedelta
    week_end = timezone.now() + timedelta(days=7)
    upcoming_deadlines = Sport.objects.filter(
        sports_week__created_by=faculty,
        registration_deadline__lte=week_end,
        registration_deadline__gte=timezone.now()
    ).count()

    recent_registrations = SportRegistration.objects.filter(
        sport__sports_week__created_by=faculty
    ).select_related('student', 'sport__sports_week').order_by('-registration_date')[:10]

    context = {
        'faculty': faculty,
        'total_sports_weeks': total_sports_weeks,
        'active_sports': active_sports,
        'total_registrations': total_registrations,
        'upcoming_deadlines': upcoming_deadlines,
        'recent_registrations': recent_registrations,
    }
    return render(request, 'faculty/f_sports_week.html', context)


@login_required
def f_list_sports_week(request):
    """List all sports weeks for faculty"""
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')

    sports_weeks = SportsWeek.objects.filter(created_by=faculty).annotate(
        sport_count=Count('sports')
    ).order_by('-start_date')

    return render(request, 'faculty/f_list_sports_week.html', {'sports_weeks': sports_weeks})


@login_required
def f_add_sports_week(request):
    """Create a new sports week"""
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')

    if request.method == 'POST':
        form = SportsWeekForm(request.POST)
        if form.is_valid():
            sports_week = form.save(commit=False)
            sports_week.created_by = faculty
            sports_week.save()
            messages.success(request, "Sports Week created successfully!")
            return redirect('faculty_list_sports_week')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SportsWeekForm()

    return render(request, 'faculty/f_add_sports_week.html', {'form': form, 'edit': False})


@login_required
def f_edit_sports_week(request, week_id):
    """Edit an existing sports week"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sports_week = SportsWeek.objects.get(id=week_id, created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except SportsWeek.DoesNotExist:
        messages.error(request, "Sports Week not found.")
        return redirect('faculty_list_sports_week')

    if request.method == 'POST':
        form = SportsWeekForm(request.POST, instance=sports_week)
        if form.is_valid():
            form.save()
            messages.success(request, "Sports Week updated successfully!")
            return redirect('faculty_list_sports_week')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SportsWeekForm(instance=sports_week)

    return render(request, 'faculty/f_add_sports_week.html', {'form': form, 'edit': True, 'week': sports_week})


@login_required
def f_manage_sports(request, week_id):
    """Manage sports under a specific sports week"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sports_week = SportsWeek.objects.get(id=week_id, created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except SportsWeek.DoesNotExist:
        messages.error(request, "Sports Week not found.")
        return redirect('faculty_list_sports_week')

    sports = Sport.objects.filter(sports_week=sports_week).annotate(
        registration_count=Count('registrations')
    )

    context = {
        'sports_week': sports_week,
        'sports': sports,
        'today': timezone.now(),
    }
    return render(request, 'faculty/f_manage_sports.html', context)


@login_required
def f_add_sport(request, week_id):
    """Add a sport to a specific sports week"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sports_week = SportsWeek.objects.get(id=week_id, created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except SportsWeek.DoesNotExist:
        messages.error(request, "Sports Week not found.")
        return redirect('faculty_list_sports_week')

    if request.method == 'POST':
        form = SportForm(request.POST)
        if form.is_valid():
            sport = form.save(commit=False)
            sport.sports_week = sports_week
            sport.save()
            messages.success(request, f"Sport '{sport.sport_name}' added successfully!")
            return redirect('faculty_manage_sports', week_id=week_id)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SportForm()

    return render(request, 'faculty/f_add_sport.html', {'form': form, 'sports_week': sports_week})


@login_required
def f_edit_sport(request, sport_id):
    """Edit an existing sport"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sport = Sport.objects.get(id=sport_id, sports_week__created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('faculty_list_sports_week')

    if request.method == 'POST':
        form = SportForm(request.POST, instance=sport)
        if form.is_valid():
            form.save()
            messages.success(request, f"Sport '{sport.sport_name}' updated successfully!")
            return redirect('faculty_manage_sports', week_id=sport.sports_week.id)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SportForm(instance=sport)

    return render(request, 'faculty/f_add_sport.html', {
        'form': form,
        'sports_week': sport.sports_week,
        'edit': True,
        'sport': sport,
    })


@login_required
def f_delete_sport(request, sport_id):
    """Delete a sport"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sport = Sport.objects.get(id=sport_id, sports_week__created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('faculty_list_sports_week')

    week_id = sport.sports_week.id
    if request.method == 'POST':
        sport_name = sport.sport_name
        sport.delete()
        messages.success(request, f"Sport '{sport_name}' deleted successfully.")

    return redirect('faculty_manage_sports', week_id=week_id)


@login_required
def f_view_registrations(request, sport_id):
    """View all registrations for a specific sport"""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sport = Sport.objects.get(id=sport_id, sports_week__created_by=faculty)
    except Faculty.DoesNotExist:
        messages.error(request, "Faculty profile not found.")
        return redirect('faculty_dash')
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('faculty_list_sports_week')

    registrations = SportRegistration.objects.filter(sport=sport).select_related('student')
    context = {
        'sport': sport,
        'registrations': registrations,
    }
    return render(request, 'faculty/f_view_registrations.html', context)


# ===================================================
# STUDENT – Sports Week Views
# ===================================================

@login_required
def student_sports_week_list(request):
    """Students view all active/upcoming sports weeks"""
    sports_weeks = SportsWeek.objects.filter(
        status__in=['upcoming', 'active']
    ).annotate(sport_count=Count('sports')).order_by('start_date')

    return render(request, 'students/sports_week_list.html', {'sports_weeks': sports_weeks})


@login_required
def student_sports_week_detail(request, week_id):
    """Students view the details of a sports week and its sports"""
    try:
        sports_week = SportsWeek.objects.get(id=week_id)
    except SportsWeek.DoesNotExist:
        messages.error(request, "Sports Week not found.")
        return redirect('student_sports_week_list')

    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        student = None

    sports = Sport.objects.filter(sports_week=sports_week).annotate(
        registration_count=Count('registrations')
    )

    registered_sport_ids = []
    if student:
        registered_sport_ids = list(
            SportRegistration.objects.filter(student=student, sport__sports_week=sports_week)
            .values_list('sport_id', flat=True)
        )

    context = {
        'sports_week': sports_week,
        'sports': sports,
        'registered_sport_ids': registered_sport_ids,
        'student': student,
    }
    return render(request, 'students/sports_week_detail.html', context)


@login_required
def student_register_sport(request, sport_id):
    """Student registers for a sport"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')

    try:
        sport = Sport.objects.get(id=sport_id)
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('student_sports_week_list')

    # Check registration status
    is_registered = SportRegistration.objects.filter(student=student, sport=sport).exists()

    if request.method == 'POST':
        # Validation
        if timezone.now() > sport.registration_deadline:
            messages.error(request, "Registration deadline has passed for this sport.")
            return redirect('student_register_sport', sport_id=sport.id)

        if is_registered:
            messages.warning(request, "You are already registered for this sport.")
            return redirect('student_register_sport', sport_id=sport.id)

        if sport.current_participants >= sport.max_participants:
            messages.error(request, "This sport has reached maximum participant capacity.")
            return redirect('student_register_sport', sport_id=sport.id)

        team_name = request.POST.get('team_name', '').strip()
        additional_notes = request.POST.get('additional_notes', '').strip()
        
        # Validation for team sport
        if sport.sport_type == 'team' and not team_name:
            messages.error(request, "Team name is required for team sports.")
            return redirect('student_register_sport', sport_id=sport.id)

        # Create Sport Registration
        SportRegistration.objects.create(
            student=student,
            sport=sport,
            team_name=team_name or None,
            additional_notes=additional_notes or None,
        )
        
        # If team sport, create Team model
        if sport.sport_type == 'team':
            team = Team.objects.create(
                sport=sport,
                team_name=team_name,
                captain=student
            )
            # Add captain as the first member
            TeamMember.objects.create(team=team, student=student)

        # Update participant count
        sport.current_participants += 1
        sport.save()
        
        messages.success(request, f"Successfully registered for {sport.sport_name}!")
        return redirect('student_register_sport', sport_id=sport.id)

    context = {
        'sport': sport,
        'is_registered': is_registered,
        'student': student
    }
    return render(request, 'students/my_sport_registration.html', context)


@login_required
def student_my_sport_registrations(request):
    """View all of a student's sport registrations"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')

    registrations = SportRegistration.objects.filter(student=student).select_related(
        'sport__sports_week'
    ).order_by('-registration_date')

    return render(request, 'students/my_sport_registrations.html', {'registrations': registrations})


@login_required
def my_team(request):
    """View teams the student is a member of or captains"""
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_dash')

    teams_as_member = Team.objects.filter(members__student=student).select_related('sport').prefetch_related('members__student')
    teams_as_captain = Team.objects.filter(captain=student).select_related('sport')

    return render(request, 'students/my_teams.html', {
        'member_teams': teams_as_member,
        'captain_teams': teams_as_captain,
    })

@login_required
def add_team_members(request, team_id):
    """View for captain to add members to their team by roll number."""
    try:
        student_captain = Student.objects.get(user=request.user)
        team = Team.objects.get(id=team_id, captain=student_captain)
    except (Student.DoesNotExist, Team.DoesNotExist):
        messages.error(request, "Team not found or you are not the captain.")
        return redirect('my_team')

    if request.method == 'POST':
        enrollment_no = request.POST.get('enrollment_no')
        try:
            student_to_add = Student.objects.filter(roll_no__iexact=enrollment_no).first()
            
            if student_to_add:
                # Check if team is full
                if team.is_full:
                    messages.warning(request, f"Team '{team.team_name}' is already full.")
                # Check if student is already in the team
                elif TeamMember.objects.filter(team=team, student=student_to_add).exists():
                    messages.info(request, f"{student_to_add.name} is already a member of this team.")
                elif team.captain == student_to_add:
                    messages.info(request, "You are already the captain of this team.")
                else:
                    TeamMember.objects.create(team=team, student=student_to_add)
                    messages.success(request, f"Successfully added student {student_to_add.name}!")
            else:
                # Fallback: Add to player_list if not a registered student (to avoid strict verification issues)
                if team.player_list:
                    team.player_list += f", {enrollment_no}"
                else:
                    team.player_list = enrollment_no
                
                team.save()
                messages.success(request, f"Enrollment number {enrollment_no} added to team list (Profile not found).")
                
        except Exception as e:
            messages.error(request, f"Error adding member: {str(e)}")
        
        # Redirect to the sport-week page (as requested)
        if team.sport and team.sport.sports_week:
            return redirect('student_sports_week_detail', week_id=team.sport.sports_week.id)
        return redirect('my_team')

    return render(request, 'students/add_team_members.html', {'team': team})

@login_required
def team_details(request, team_id):
    """View to show detailed information about a team."""
    try:
        student = Student.objects.get(user=request.user)
        # Check if student is captain or member
        team = Team.objects.get(id=team_id)
        is_captain = (team.captain == student)
        is_member = TeamMember.objects.filter(team=team, student=student).exists()
        
        if not (is_captain or is_member):
            messages.error(request, "Access denied. You are not a member of this team.")
            return redirect('my_team')
            
    except (Student.DoesNotExist, Team.DoesNotExist):
        messages.error(request, "Team not found.")
        return redirect('my_team')

    members = team.members.exclude(student=team.captain).select_related('student')
    print(f"DEBUG: Team {team.team_name} count: {team.participant_count}")
    return render(request, 'students/team_details.html', {
        'team': team,
        'members': members,
        'is_captain': is_captain
    })


@login_required
def f_manage_teams(request, sport_id):
    """Faculty view to approve/reject team registrations for a sport."""
    try:
        faculty = Faculty.objects.get(user=request.user)
        sport = Sport.objects.get(id=sport_id, sports_week__created_by=faculty)
    except (Faculty.DoesNotExist, Sport.DoesNotExist):
        messages.error(request, "Access denied or sport not found.")
        return redirect('faculty_dash')

    teams = Team.objects.filter(sport=sport).prefetch_related('members__student')
    return render(request, 'faculty/f_manage_teams.html', {'sport': sport, 'teams': teams})

@login_required
def f_approve_team(request, team_id):
    """Faculty view to approve a team."""
    try:
        team = Team.objects.get(id=team_id, sport__sports_week__created_by__user=request.user)
        team.status = 'approved'
        team.save()
        messages.success(request, f"Team '{team.team_name}' approved!")
    except Team.DoesNotExist:
        messages.error(request, "Team not found.")
    
    return redirect('f_manage_teams', sport_id=team.sport.id)

@login_required
def f_reject_team(request, team_id):
    """Faculty view to reject a team."""
    try:
        team = Team.objects.get(id=team_id, sport__sports_week__created_by__user=request.user)
        team.status = 'rejected'
        team.save()
        messages.success(request, f"Team '{team.team_name}' rejected.")
    except Team.DoesNotExist:
        messages.error(request, "Team not found.")
    
    return redirect('f_manage_teams', sport_id=team.sport.id)

@login_required
def f_start_tournament(request, sport_id):
    """Faculty view to generate the tournament bracket."""
    try:
        sport = Sport.objects.get(id=sport_id, sports_week__created_by__user=request.user)
        if sport.is_tournament_started:
            messages.warning(request, "Tournament has already started!")
        else:
            success, message = tournament_logic.generate_bracket(sport)
            if success:
                messages.success(request, message)
            else:
                messages.error(request, message)
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
    
    return redirect('faculty_manage_sports', week_id=sport.sports_week.id)

@login_required
def f_tournament_matches(request, sport_id):
    """Faculty view to list matches for a sport and update results."""
    try:
        sport = Sport.objects.get(id=sport_id, sports_week__created_by__user=request.user)
        matches = Match.objects.filter(sport=sport).order_by('round_number', 'match_number')
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('faculty_dash')

    return render(request, 'faculty/f_tournament_matches.html', {'sport': sport, 'matches': matches})

@login_required
def f_update_match_result(request, match_id):
    """Faculty view to update the winner of a match."""
    try:
        match = Match.objects.get(id=match_id, sport__sports_week__created_by__user=request.user)
    except Match.DoesNotExist:
        messages.error(request, "Match not found.")
        return redirect('faculty_dash')

    if request.method == 'POST':
        form = MatchResultForm(request.POST, match=match)
        if form.is_valid():
            winner = form.cleaned_data['winner']
            success, message = tournament_logic.update_match_winner(match, winner)
            if success:
                messages.success(request, message)
            else:
                messages.error(request, message)
            return redirect('f_tournament_matches', sport_id=match.sport.id)
    else:
        form = MatchResultForm(match=match)

    return render(request, 'faculty/f_update_match_result.html', {'match': match, 'form': form})

@login_required
def view_tournament_bracket(request, sport_id):
    """Public view to see the tournament bracket."""
    try:
        sport = Sport.objects.get(id=sport_id)
        matches = Match.objects.filter(sport=sport).order_by('round_number', 'match_number')
        
        # Organize matches by round for easier rendering
        rounds = {}
        for m in matches:
            if m.round_number not in rounds:
                rounds[m.round_number] = []
            rounds[m.round_number].append(m)
        
        sorted_rounds = sorted(rounds.items())
        
    except Sport.DoesNotExist:
        messages.error(request, "Sport not found.")
        return redirect('student_sports_week_list')

    return render(request, 'students/tournament_bracket.html', {
        'sport': sport,
        'rounds': sorted_rounds
    })