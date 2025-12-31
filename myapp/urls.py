from django.urls import path
from . import views 

urlpatterns = [
    # signup 
      path('signup/', views.student_signup, name='student_signup'),


    # login url 
    path('login/', views.user_login, name='login'),
    path('admin-login/', views.user_login, name='admin_login'),
    path('admin-logout/', views.user_logout, name='admin_logout'),

    # logout url
    path('logout/', views.user_logout, name='logout'),

    # student url 
    path('',views.index, name="index"),
    path('student_dash/',views.student_dash, name="student_dash"),
    path('admin/',views.admin, name="admin"),
    path('club/',views.club, name="club"),
    path('events/',views.events, name="events"),
    path('events/<int:event_id>/', views.event_detail, name='event_detail'),
    path('events/register/<int:event_id>/', views.register_event, name='register_event'),
    path('internships/',views.internships, name="internships"),
    path('internships/register/<int:internship_id>/', views.register_internship, name='register_internship'),
    path('profile/',views.profile, name="profile"),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('request-club/', views.request_club, name='request_club'),
    path('clubs/join/<int:club_id>/', views.join_club, name='join_club'),
    path('report/', views.student_report, name='student_report'),

    
    #faculty urls

    path('faculty-dashboard',views.f_dash, name="faculty_dash"),
    path('faculty-club',views.f_club, name="faculty_club"),
    path('faculty-add-club',views.f_add_club, name="faculty_add_club"),
    path('faculty-list-club',views.f_list_club, name="faculty_list_club"),
    path('faculty-event',views.f_event, name="faculty_event"),
    path('faculty-add-event',views.f_add_event, name="faculty_add_event"),
    path('faculty-list-event',views.f_list_event, name="faculty_list_event"),
    path('faculty-internship',views.f_intern, name="faculty_internship"),
    path('faculty-add-internship',views.f_add_intern, name="faculty_add_internship"),
    path('faculty-list-internship',views.f_list_intern, name="faculty_list_internship"),
    path('f-study-material',views.f_smaterial, name="faculty_study_material"),
    path('f-add-study-material',views.f_add_smaterial, name="faculty_add_study_material"),
    path('f-list-study-material',views.f_list_smaterial, name="faculty_list_study_material"),
    path('delete-study-material/<int:material_id>/', views.delete_smaterial, name='delete_smaterial'),
    path('edit-study-material/<int:material_id>/', views.edit_smaterial, name='edit_smaterial'),
    path('faculty-profile',views.f_profile, name="faculty_profile"),
    path('faculty-edit-profile/', views.faculty_edit_profile, name='faculty_edit_profile'),
    path('faculty-report',views.f_report, name="faculty_report"),
    

    #Admin urls
    path('Admin-dashboard',views.a_dash, name="a_dash"),
    path('Admin-club',views.a_club, name="admin_club"),
    path('Admin-event',views.a_event, name="admin_event"),
    path('Admin-internship',views.a_intern, name="admin_internship"),
    path('Admin-faculty',views.a_faculty, name="admin_faculty"),
    path('Admin-add-internship', views.a_add_intern, name='admin_add_internship'),
    path('view-internship/<int:internship_id>/', views.view_internship, name='view_internship'),
    path('delete-internship/<int:internship_id>/', views.delete_internship, name='delete_internship'),
  
    path('add-faculty', views.add_faculty, name='add_faculty'),
    path('delete-faculty/<int:faculty_id>/', views.delete_faculty, name='delete_faculty'),
    path('edit-faculty/<int:faculty_id>/', views.edit_faculty, name='edit_faculty'),
    path('Admin-list-faculty',views.a_list_faculty, name="admin_list_faculty"),
    path('Admin-approval',views.a_approval, name="admin_approval"),
    path('Admin-approvedapp',views.a_approvedapp, name="admin_approvedapp"),
    path('Admin-pendingapp',views.a_pendingapp, name="admin_pendingapp"),
    path('Admin-report',views.a_report, name="admin_report"),
    path('view-report/<int:report_id>/', views.view_report, name='view_report'),
    path('edit-report/<int:report_id>/', views.edit_report, name='edit_report'),
    path('delete-report/<int:report_id>/', views.delete_report, name='delete_report'),
    path('approve-club-request/<int:request_id>/', views.approve_club_request, name='approve_club_request'),
    path('reject-club-request/<int:request_id>/', views.reject_club_request, name='reject_club_request'),
    #path('admin_dash/',views.admin_dash ,name="admin_dash")


]

