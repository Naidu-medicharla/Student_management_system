from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

class CustomUserManager(BaseUserManager):
    def create_user(self, username, password=None, usertype='student', **extra_fields):
        if not username:
            raise ValueError('Users must have a username')
        user = self.model(username=username, usertype=usertype, **extra_fields)
        user.set_password(password)
        user.is_active = True  # Ensure the user is active by default
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('usertype', 'faculty')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        return self.create_user(username, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):
    USER_TYPE_CHOICES = (
        ('student', 'Student'),
        ('faculty', 'Faculty'),
    )
    SECTION_CHOICES = (
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        (None, 'None'), 
    )

    username = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=255, default='Unknown')  # Add default value for name
    branch = models.CharField(max_length=100, default='Unknown')  # Default value for branch
    year = models.IntegerField(default=1)  # Default value for year, assuming first year
    email = models.EmailField(max_length=255, unique=True, null=True, blank=True)
    section = models.CharField(max_length=1, choices=SECTION_CHOICES, null=True, blank=True)
    usertype = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)  # Dropdown for user type
    is_staff = models.BooleanField(default=False)  # Required for admin access
    is_active = models.BooleanField(default=True)  # Determines if the user can log in
    profile_photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)
    college = models.CharField(max_length=255, default='Unknown')
    subjects = models.TextField(blank=True, null=True)  # Field for subjects (comma-separated)
    regulation = models.CharField(max_length=10,blank=True)
    qualification=models.CharField(max_length=100,default='Unknown')
    # room_no=models.CharField(max_length=10,default='Unknown')
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['name', 'email']  # Specify required fields 'name', 'branch', 'year'

    objects = CustomUserManager()
    
    def __str__(self):
        return self.username
    def get_subjects_list(self):
        if self.subjects:
            return [subject.strip() for subject in self.subjects.split(',')]
        return []




class PasswordResetOTP(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)  # 6-digit OTP
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        # Check if the OTP is still valid (e.g., valid for 10 minutes)
        return not self.is_used and (timezone.now() - self.created_at).total_seconds() < 600
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ProfilePhotoForm

@login_required
def upload_photo(request):
    if request.method == 'POST':
        form = ProfilePhotoForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('student_home')  # Redirect to home page after upload
    return redirect('student_home')  # Redirect if not a POST request

# models.py
from django.db import models

#
class Section(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
####
# models.py
from django.db import models

class Subject(models.Model):
    branch_choices = [
        ('ECE', 'ECE'),
        ('CSE', 'CSE'),
        ('MECH', 'MECH'),
        ('EEE', 'EEE'),
        ('CIVIL', 'CIVIL'),
        # Add other branches as needed
    ]
    name = models.CharField(max_length=100)
    branch = models.CharField(max_length=100)
    year = models.IntegerField()
    faculty = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,null=True)  # Assuming each subject is linked to a faculty
  
    def __str__(self):
        return f"{self.name} ({self.branch} - Year {self.year} )"


########
from django.conf import settings
from django.db import models

class FacultyCode(models.Model):
    branch = models.CharField(max_length=100)
    year = models.CharField(max_length=100)
    section = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    code = models.CharField(max_length=100)
    start_time= models.TimeField(default="00:00:00") 
    end_time = models.TimeField(default="00:00:00") 
    expiration_time = models.DateTimeField(default=timezone.now)
    generated_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # Foreign key to User model
    def __str__(self):
        return f'{self.subject} - {self.code}'

from django.db import models
from django.conf import settings

class Submission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    branch = models.CharField(max_length=100)
    year = models.CharField(max_length=100)
    section = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    date_submitted = models.DateTimeField(auto_now_add=True)
    unique_code = models.CharField(max_length=100,default='default_code')
    start_time = models.TimeField(blank=True, null=True)  # Use TimeField for start time
    end_time = models.TimeField(blank=True, null=True)    # Use TimeField for end time
    is_present = models.BooleanField(default=True)

    def __str__(self):
        return f'Submission by {self.user} for {self.subject} from {self.start_time} to {self.end_time}'
    @staticmethod
    def remove_submission(username, date_submitted, unique_code):
        try:
            submission = Submission.objects.get(
                user__username=username,
                date_submitted=date_submitted,
                unique_code=unique_code
            )
            submission.delete()
            return True
        except Submission.DoesNotExist:
            return False

#timetable
from django.db import models

class Timetable(models.Model):
    DAYS = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]

    branch = models.CharField(max_length=100)
    year = models.CharField(max_length=10)
    section = models.CharField(max_length=10)
    day = models.CharField(max_length=10, choices=DAYS)
    time = models.CharField(max_length=20)  # Adjust according to your needs (e.g., '09:00 AM - 10:00 AM')
    name = models.CharField(max_length=100)  # Subject name

    def __str__(self):
        return f"{self.day} - {self.name} ({self.time})"







# FacuktyTimetable
# models.py
from django.db import models
from django.contrib.auth.models import User

class FacultyTimetable(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,null=True)  # Associate with the User model
    year = models.CharField(max_length=10)  # Example: "2023"
    section = models.CharField(max_length=10)  # Example: "A", "B", etc.
    day = models.CharField(max_length=9)  # Day of the week
    time = models.CharField(max_length=50)  # Example: "9:00 AM - 10:00 AM"

    def __str__(self):
        return f"{self.year} - {self.section} - {self.day} - {self.time}"





