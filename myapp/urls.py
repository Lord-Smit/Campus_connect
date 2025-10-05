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
    path('internships/',views.internships, name="internships"),
    path('profile/',views.profile, name="profile"),
    path('logout/',views.logout, name="logout"),
    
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
    path('faculty-profile',views.f_profile, name="faculty_profile"),
    path('faculty-report',views.f_report, name="faculty_report"),
    

    #Admin urls
    path('Admin-dashboard',views.a_dash, name="a_dash"),
    path('Admin-club',views.a_club, name="admin_club"),
    path('Admin-event',views.a_event, name="admin_event"),
    path('Admin-internship',views.a_intern, name="admin_internship"),
    path('Admin-faculty',views.a_faculty, name="admin_faculty"),
  
    path('add-faculty', views.add_faculty, name='add_faculty'),
    path('Admin-list-faculty',views.a_list_faculty, name="admin_list_faculty"),
    path('Admin-approval',views.a_approval, name="admin_approval"),
    path('Admin-approvedapp',views.a_approvedapp, name="admin_approvedapp"),
    path('Admin-pendingapp',views.a_pendingapp, name="admin_pendingapp"),
    path('Admin-report',views.a_report, name="admin_report"),
    #path('admin_dash/',views.admin_dash ,name="admin_dash")


]

