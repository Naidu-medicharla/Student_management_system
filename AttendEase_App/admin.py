from django.contrib import admin
from .models import CustomUser
from django.contrib.auth.admin import UserAdmin
from .models import PasswordResetOTP

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'name', 'email', 'branch', 'year', 'college','regulation', 'section', 'usertype', 'is_active', 'subjects','qualification')  # Add subjects
    list_filter = ('usertype', 'section', 'is_active')  # Add section filter
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('name', 'email', 'college','regulation', 'branch', 'year', 'section', 'subjects','qualification')}),  # Add subjects
        ('Permissions', {'fields': ('usertype', 'is_active', 'is_staff', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'name', 'email', 'college','regulation', 'branch', 'year', 'section', 'usertype', 'subjects','qualification', 'password1', 'password2', 'is_active', 'is_staff', 'is_superuser'),  # Add subjects
        }),
    )
    search_fields = ('username', 'name', 'branch', 'email', 'college','regulation', 'year', 'section', 'subjects','qualification')  # Add subjects
    ordering = ('username',)

admin.site.register(CustomUser, CustomUserAdmin)




class PasswordResetOTPAdmin(admin.ModelAdmin):
    list_display = ['user', 'otp', 'created_at', 'is_used']
    search_fields = ['user__email']
    list_filter = ['is_used', 'created_at']

admin.site.register(PasswordResetOTP, PasswordResetOTPAdmin)


#test code

# admin.py
# admin.py

# admin.py


from django.contrib import admin
from .models import Subject

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'branch', 'year')
    list_filter = ('branch', 'year')
    search_fields = ('name',)


####
# admin.py
from django.contrib import admin
from .models import FacultyCode,Submission

class FacultyCodeAdmin(admin.ModelAdmin):
    list_display = ('branch', 'year', 'section', 'subject','start_time','end_time',  'code', 'generated_at','user')

admin.site.register(FacultyCode, FacultyCodeAdmin)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'branch', 'year', 'section', 'start_time', 'end_time','subject', 'date_submitted','unique_code')
    search_fields = ('user__username', 'subject')  # Allow searching by username and subject

admin.site.register(Submission, SubmissionAdmin)

#timmetable
from django.contrib import admin
from .models import Timetable

class TimetableAdmin(admin.ModelAdmin):
    list_display = ('day', 'branch', 'year', 'section', 'time', 'name')
    list_filter = ('day', 'branch', 'year', 'section')

admin.site.register(Timetable, TimetableAdmin)

# AttendEase_App/admin.py

#Facylty time table
# admin.py
from django.contrib import admin
from .models import FacultyTimetable

class FacultyTimetableAdmin(admin.ModelAdmin):
    list_display = ('year', 'section', 'day', 'time')  # Display these fields in the admin list view
    search_fields = ('year', 'section', 'day')  # Enable search for these fields

admin.site.register(FacultyTimetable, FacultyTimetableAdmin)



