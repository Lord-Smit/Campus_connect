from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Student, Faculty, AdminProfile, Club, Event, Internship, StudyMaterial, StudentClubRegistration, StudentEventRegistration, Report


admin.site.register(Student)
admin.site.register(Club)
admin.site.register(Event)
admin.site.register(StudentClubRegistration)
admin.site.register(StudentEventRegistration)
admin.site.register(StudyMaterial)
admin.site.register(Faculty)
admin.site.register(AdminProfile)
admin.site.register(Internship)
admin.site.register(Report)

