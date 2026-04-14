from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login,logout
from .forms import LoginForm, ForgotPasswordForm, OTPForm
from .models import CustomUser
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings
import random
from .models import PasswordResetOTP


def home(request):
    student_error = None
    faculty_error = None

    if request.method == 'POST':
        if 'student_username' in request.POST:  # Detect student login form submission
            username = request.POST.get('student_username')
            password = request.POST.get('student_password')
            user = authenticate(request, username=username, password=password)
            if user is not None and user.usertype == 'student':
                login(request, user)
                return redirect('student_home')
            else:
                student_error = 'Invalid credentials or not a student.'
        
        elif 'faculty_username' in request.POST:  # Detect faculty login form submission
            username = request.POST.get('faculty_username')
            password = request.POST.get('faculty_password')
            user = authenticate(request, username=username, password=password)
            if user is not None and user.usertype == 'faculty':
                login(request, user)
                return redirect('faculty_index')
            else:
                faculty_error = 'Invalid credentials or not a faculty member.'

    return render(request, 'Home.html', {
        'student_error': student_error,
        'faculty_error': faculty_error,
    })
# views.py
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate
from .models import CustomUser
from .serializers import CustomUserSerializer

class LoginView(APIView):
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        
        # Authenticate the user
        user = authenticate(username=username, password=password)

        if user:
            # Create or get token for the user
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "token": token.key,
                "user": CustomUserSerializer(user).data
            })
        else:
            return Response({"error": "Invalid credentials"}, status=400)

class UserDetailView(APIView):
    authentication_classes = [TokenAuthentication]  # Use TokenAuthentication
    permission_classes = [IsAuthenticated]  # Ensure the user is authenticated
    
    def get(self, request):
        # Access the user through the request's authenticated user (DRF handles this)
        user = request.user
        return Response(CustomUserSerializer(user).data)


def student_home(request):
    # Ensure the template 'studenthome.html' exists in the templates folder
    return render(request, 'studenthome.html')

def faculty_index(request):
    # Ensure the template 'facultyhome.html' exists in the templates folder
    return render(request, 'FacultyIndex.html')
def faculty_home(request):
    # Ensure the template 'facultyhome.html' exists in the templates folder
    return render(request, 'FacultyHome.html')
def student_dashboard(request):
    # Render a dashboard page
    return render(request, 'dashboard.html')

def password_change(request):
    # Handle password change logic here or use Django's built-in view
    return render(request, 'password_change.html')

def logout_view(request):
    logout(request)
    return redirect('home')  # Redirect to index page after logout

# forgot password

def forgot_password(request):

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        try:
            user = CustomUser.objects.get(username=username, email=email)
            otp = str(random.randint(100000, 999999))
            PasswordResetOTP.objects.create(user=user, otp=otp, created_at=timezone.now(), is_used=False)

            send_mail(
                'Your OTP for Password Reset',
                f'Your OTP is {otp}. It is valid for 10 minutes.',
                'your_email@example.com',
                [user.email],
                fail_silently=False,
            )
            messages.success(request, f'OTP has been sent to your email: {user.email}.')
            return redirect('forgot_password')
        except CustomUser.DoesNotExist:
            messages.error(request, 'User with this username and email does not exist.')
    return render(request, 'forgot_password.html')

def verify_otp(request, username):
    if request.method == 'POST':
        otp = request.POST.get('otp')
        try:
            user = CustomUser.objects.get(username=username)
            otp_record = PasswordResetOTP.objects.get(user=user, otp=otp, is_used=False)
            if not otp_record.is_valid():
                messages.error(request, 'OTP has expired or is invalid.')
                return redirect('forgot_password')

            otp_record.is_used = True
            otp_record.save()
            otp_record.delete()

            return redirect('forgot_password', username=username)
        except (CustomUser.DoesNotExist, PasswordResetOTP.DoesNotExist):
            messages.error(request, 'Invalid OTP or user not found.')
    return render(request, 'forgot_password.html', {'username': username})

def reset_password(request, username):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'forgot_password.html', {'username': username})

        user = CustomUser.objects.get(username=username)
        user.set_password(new_password)
        user.save()
        messages.success(request, 'Your password has been reset successfully.')
        return redirect('student_login')
    return render(request, 'forgot_password.html', {'username': username})

from django.contrib.auth.decorators import login_required

@login_required
def change_password(request,username = None):
    if username is None:
        username = request.user.username
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if old_password == new_password:
            messages.error(request,'Passwords does not match as old password.')
            return render(request,'change_password.html',{'username':username})

        if new_password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'change_password.html', {'username': username})

        user = CustomUser.objects.get(username=username)
        user.set_password(new_password)
        user.save()
        messages.success(request, 'Your password has been reset successfully.')
        return redirect('home')
    return render(request, 'change_password.html', {'username': username})


from django.contrib.auth.decorators import login_required
from .forms import ProfilePhotoForm

@login_required
def upload_photo_std(request):
    if request.method == 'POST':
        form = ProfilePhotoForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('student_home')  # Redirect to home page after upload
    return redirect('student_home')  # Redirect if not a POST request

def upload_photo_fac(request):
    if request.method == 'POST':
        form = ProfilePhotoForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('faculty_index')  # Redirect to home page after upload
    return redirect('faculty_index')
#test code
# views.py
# views.py




# views.py

# for visibility of subjects

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Subject  # Import the Subject model

@login_required
def attendance(request):
    # Get the logged-in user
    user = request.user
    
    # Retrieve the branch and year of the user
    branch = user.branch if hasattr(user, 'branch') else "Unknown"
    year = user.year if hasattr(user, 'year') else 1  # Default to 1st year
    
    # Get subjects from the database based on the branch and year
    subjects = Subject.objects.filter(branch=branch, year=year)
    
    # Context to pass to the template
    context = {
        'username': user.username,
        'branch': branch,
        'year': year,
        'subjects': subjects,
    }
    
    return render(request, 'Attendance.html', context)
#for adding calender
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def student_view(request):
    return render(request, 'StudentView.html')
def faculty_view(request):
    return render(request, 'FacultyView.html' )

#for faculty
# views.py
import json  # Import json module
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import CustomUser, FacultyCode

def get_user_branch(request):
    if request.user.is_authenticated:
        user = request.user
        branch = user.branch  # Assuming CustomUser has a branch field
        return JsonResponse({'branch': branch})
    return JsonResponse({'error': 'User not authenticated'}, status=401)

import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import Subject, FacultyCode

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import FacultyCode, Subject
import json

@login_required
def get_subjects(request, year=None):  # Accept year as an optional parameter
    if request.user.is_authenticated:
        user = request.user
       
        # Assuming the user object has a branch attribute
        user_branch = user.branch  # Adjust this if your user model stores branch differently
 
        # Get subjects for the authenticated user that match their branch
        subjects_list = user.get_subjects_list()  # Assuming this method returns a list of subject names
 
        # Fetch subjects from the database based on the user's subjects list, branch, and year
        if year is not None:
            subjects = Subject.objects.filter(name__in=subjects_list, branch=user_branch, year=year)
        else:
            subjects = Subject.objects.filter(name__in=subjects_list, branch=user_branch)
 
        if subjects.exists():
            subject_details = []
            for subject in subjects:
                sections = ['A', 'B', 'C']  # Replace with actual section data if necessary
                subject_details.append({
                    'name': subject.name,
                    'year': subject.year,
                    'sections': sections,
                })
            return JsonResponse({'subjects': subject_details})
        else:
            return JsonResponse({'subjects': []})  # Return empty if no subjects found
   
    return JsonResponse({'error': 'User not authenticated'}, status=401)
 
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .models import FacultyCode, Subject  # Import your models
from django.utils import timezone

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .models import FacultyCode, Subject  # Import your models
from django.utils import timezone

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .models import FacultyCode, Subject  # Import your models
from django.utils import timezone
from datetime import datetime  # Import datetime for time parsing

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .models import FacultyCode, Subject  # Import your models
from django.utils import timezone
from datetime import datetime  # Import datetime for time parsing

@csrf_exempt
@login_required
def generate_code(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            # Extract data from the request
            branch = data.get('branch')
            year = data.get('year')
            section = data.get('section')
            subject = data.get('subject')
            code = data.get('code')
            start_time = data.get('start_time')  # Get start time
            end_time = data.get('end_time')      # Get end time
            expiration_time = data.get('expiration_time')
            # Validate that the subject belongs to the user's branch
            subject_obj = Subject.objects.filter(name=subject, branch=request.user.branch, year=year).first()
            if not subject_obj:
                return JsonResponse({'status': 'failed', 'message': 'Subject does not belong to the user\'s branch.'}, status=400)

            # Convert time strings to valid time format (HH:MM AM/PM)
            try:
                start_time_obj = datetime.strptime(start_time, "%I:%M %p").time()  # Start time
                end_time_obj = datetime.strptime(end_time, "%I:%M %p").time()      # End time
            except ValueError:
                return JsonResponse({'status': 'failed', 'message': 'Invalid time format. Use HH:MM AM/PM.'}, status=400)

            # Save the code to the database
            FacultyCode.objects.create(
                branch=request.user.branch,
                year=year,
                section=section,
                subject=subject,
                code=code,
                generated_at=timezone.now(),
                start_time=start_time_obj,  # Save the start time object
                end_time=end_time_obj,          # Save the end time object (make sure to add this to your model)
                user=request.user,
                expiration_time=expiration_time 
            )

            return JsonResponse({'status': 'success'})
        except Exception as e:
            print(f"Error saving faculty code: {e}")  # Log the error for debugging
            return JsonResponse({'status': 'failed', 'message': str(e)}, status=400)

    return JsonResponse({'status': 'failed'}, status=400)


from datetime import datetime
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from .models import Submission, FacultyCode  # Adjust based on your project structure
import time
@csrf_exempt
@login_required





def submit_code(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            time.sleep(0)  # Simulate processing time
            
            # Extract data from the request
            branch = data.get('branch')
            year = data.get('year')
            section = data.get('section')
            subject = data.get('subject')
            entered_code = data.get('code')  # This is the unique code submitted by the user
            start_time = data.get('start_time')  # Get start time
            end_time = data.get('end_time')  # Get end time

            print(f"Received data: {data}")  # Debugging
            current_time = timezone.now()

            # Convert to time objects if they're coming as strings
            def parse_time(time_str):
                """Parse a time string formatted like '9 a.m.' or '9:50 a.m.' into a time object."""
                try:
                    return datetime.strptime(time_str.strip(), "%I %p").time()  # For '9 a.m.'
                except ValueError:
                    return datetime.strptime(time_str.strip(), "%I:%M %p").time()  # For '9:50 a.m.'

            if isinstance(start_time, str):
                start_time = parse_time(start_time)  # Parse start time
                print(f"Parsed start_time: {start_time}")  # Debugging

            if isinstance(end_time, str):
                end_time = parse_time(end_time)  # Parse end time
                print(f"Parsed end_time: {end_time}")  # Debugging

            # Check if the logged-in user is a student
            if request.user.usertype == 'student':
                code_entry = FacultyCode.objects.filter(
                    branch=branch, year=year, section=section, subject=subject, code=entered_code
                ).first()

                if code_entry:
                    # Check if the code has expired
                    expiration_time = code_entry.expiration_time
                    if current_time <= expiration_time:
                        # Save the submission if the code is still valid
                        submission = Submission.objects.create(
                            user=request.user,
                            branch=branch,
                            year=year,
                            section=section,
                            subject=subject,
                            unique_code=entered_code,
                            date_submitted=current_time
                        )
                        return JsonResponse({'status': 'success', 'message': 'Code is valid and submitted successfully!'})
                    else:
                        return JsonResponse({'status': 'error', 'message': 'Code has expired!'})
                else:
                    return JsonResponse({'status': 'error', 'message': 'Invalid code!'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Only students can submit codes!'}, status=403)

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

    return JsonResponse({'status': 'failed'}, status=400)

#to display student calender
# views.py
# views.py
from django.http import JsonResponse
from django.utils import timezone
from .models import Submission  # Ensure you import your Submission model

from django.http import JsonResponse
from django.utils import timezone

def check_attendance(request, date):
    if request.method == 'GET':
        # Parse the date string into a DateTime object
        date_obj = timezone.datetime.strptime(date, '%Y-%m-%d').date()

        # Get all faculty codes generated for the specific day
        faculty_codes = FacultyCode.objects.filter(expiration_time__date=date_obj)

        # Query the submissions for the given date (filtering by user type)
        submissions = Submission.objects.filter(
            date_submitted__date=date_obj,
            user__usertype='student'  # Ensure we only get student submissions
        )

        # Extract the unique codes submitted by students
        submitted_codes = [submission.unique_code for submission in submissions]

        # Initialize lists to hold present and absent subjects with their codes
        present_subjects = []
        absent_subjects = []

        # Check attendance based on each faculty-generated code
        for faculty_code in faculty_codes:
            if faculty_code.code in submitted_codes:
                # Student submitted the code, consider it present
                present_subjects.append(faculty_code.subject)
            else:
                # Student did not submit the code, consider it absent
                absent_subjects.append(faculty_code.subject)

        # Return present and absent subjects in the response
        return JsonResponse({
            'present_subjects': present_subjects,
            'absent_subjects': absent_subjects
        })











from django.http import JsonResponse
from .models import Subject  # Adjust the import according to your structure

from django.http import JsonResponse
from django.utils import timezone
from .models import Subject, Submission  # Ensure you have these models

def get_subjectsss(request):
    subjects = Subject.objects.values('name')  # Assuming the Subject model has a name field
    return JsonResponse({'subjects': list(subjects)})

def get_year_by_subject(request):
    subject_name = request.GET.get('subject')
    branch_name = request.GET.get('branch')  # Get the user's branch

    try:
        # Query the Subject model based on subject name and branch
        subject = Subject.objects.get(name=subject_name, branch=branch_name)  # Assuming your Subject model has a 'branch' field
        year = subject.year  # Assuming your Subject model has a 'year' field
        return JsonResponse({'year': year})
    except Subject.DoesNotExist:
        return JsonResponse({'year': None}, status=404)

from django.http import JsonResponse
from django.utils import timezone
from .models import Submission  # Make sure Submission model is imported

from django.http import JsonResponse
from django.utils import timezone
from .models import Submission
from django.views.decorators.http import require_POST

def faculty_check_attendance(request):
    if request.method == 'GET':
        date = request.GET.get('date')
        year = request.GET.get('year')
        section = request.GET.get('section')
        subject = request.GET.get('subject')

        print(f"Received date: {date}")  # Debugging output

        # Validate the date input
        try:
            date_obj = timezone.datetime.strptime(date, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return JsonResponse({'error': 'Invalid date format'}, status=400)

        faculty_branch = getattr(request.user, 'branch', None)
        if not faculty_branch:
            return JsonResponse({'error': 'User does not have a branch or is not authenticated'}, status=403)

        if not all([year, section, subject]):
            return JsonResponse({'error': 'Year, section, or subject is missing'}, status=400)

        submissions = Submission.objects.filter(
            date_submitted__date=date_obj,
            branch=faculty_branch,
            year=year,
            section=section,
            subject=subject
        )

        usernames_by_code = {}
        for submission in submissions:
            unique_code = submission.unique_code
            if unique_code not in usernames_by_code:
                usernames_by_code[unique_code] = []
            usernames_by_code[unique_code].append(submission.user.username)

        return JsonResponse({'usernames_by_code': usernames_by_code})

    return JsonResponse({'error': 'Invalid request method'}, status=405)

@require_POST
def remove_submission(request):
    username = request.POST.get('username')
    date_str = request.POST.get('date_submitted')
    unique_code = request.POST.get('unique_code')

    print(f"Received values: username='{username}', date_submitted='{date_str}', unique_code='{unique_code}'")

    # Convert the date string into a datetime object
    try:
        date_submitted = timezone.datetime.strptime(date_str, '%Y-%m-%d')
        # Keep the time component from the creation timestamp
        date_submitted_full = timezone.now()  # use the exact date and time

    except ValueError as e:
        print(f"Error parsing date: {e}")
        return JsonResponse({'status': 'error', 'message': 'Invalid date format'}, status=400)

    try:
        # Adjusting the query to ensure we're comparing the correct datetime
        submission = Submission.objects.get(
            user__username=username,
            unique_code=unique_code,
            date_submitted__date=date_submitted.date()  # Only compare the date part
        )

        submission.delete()  # Remove from the database
        return JsonResponse({'status': 'success', 'message': 'Submission removed successfully'})
    except Submission.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Submission not found'}, status=404)
    except Exception as e:
        print(f"Unexpected error: {e}")
        return JsonResponse({'status': 'error', 'message': 'An error occurred'}, status=500)

from django.shortcuts import render, redirect
from .models import Submission, FacultyCode, Subject

from django.shortcuts import render, redirect
from .models import Submission, FacultyCode, Subject

def get_subjectss(branch, year):
    return Subject.objects.filter(branch=branch, year=year).values_list('name', flat=True)

def overall_attendance(request):
    if request.user.is_authenticated:
        user_branch = request.user.branch
        user_year = request.user.year
        user_section = request.user.section

        subjects = get_subjectss(user_branch, user_year)

        total_present_overall = 0
        total_absent_overall = 0
        total_codes_overall = 0

        subject_data = {subject: {'present': 0, 'absent': 0, 'total_codes': 0, 'present_percentage': 0, 'absent_percentage': 0} for subject in subjects}

        for subject in subjects:
            total_codes = FacultyCode.objects.filter(branch=user_branch, year=user_year, section=user_section, subject=subject).count()
            submitted_codes = Submission.objects.filter(user=request.user, branch=user_branch, year=user_year, section=user_section, subject=subject).count()

            # Debugging output
            print(f"Subject: {subject}, Total Codes: {total_codes}, Submitted Codes: {submitted_codes}")

            present = submitted_codes
            absent = total_codes - submitted_codes

            total_present_overall += present
            total_absent_overall += absent
            total_codes_overall += total_codes

            if total_codes > 0:
                present_percentage = round((present / total_codes) * 100)
                absent_percentage = round((absent / total_codes) * 100)
            else:
                present_percentage = absent_percentage = 0

            subject_data[subject]['total_codes'] = total_codes
            subject_data[subject]['present'] = present
            subject_data[subject]['absent'] = absent
            subject_data[subject]['present_percentage'] = present_percentage
            subject_data[subject]['absent_percentage'] = absent_percentage

        if total_codes_overall > 0:
            overall_present_percentage = round((total_present_overall / total_codes_overall) * 100)
        else:
            overall_present_percentage = 0

        context = {
            'subject_data': subject_data,
            'overall_present_percentage': overall_present_percentage,
            'total_present': total_present_overall,
            'total_absent': total_absent_overall,
            'total_codes_overall': total_present_overall + total_absent_overall,
        }

        return render(request, 'OverallAttendance.html', context)
    else:
        return redirect('login')


#timetable
from django.shortcuts import render
from .models import Timetable

def timetable(request):
    user_branch = request.user.branch
    user_year = request.user.year
    user_section = request.user.section

    # Fetch timetable data for the user
    timetable_data = Timetable.objects.filter(
        branch=user_branch,
        year=user_year,
        section=user_section
    ).order_by('day')  # Order by day if needed

    # Organize data by day
    days = {
        'monday': [],
        'tuesday': [],
        'wednesday': [],
        'thursday': [],
        'friday': [],
        'saturday': [],
        'sunday': []
    }

    for entry in timetable_data:
        days[entry.day.lower()].append(entry)

    return render(request, 'Timetable.html', {'days': days})


#for to visible overall to faculty
def get_users(request):
    branch = request.GET.get('branch')
    year = request.GET.get('year')
    section = request.GET.get('section')

    users = CustomUser.objects.filter(branch=branch, year=year, section=section).values('username')
    user_list = list(users)

    return JsonResponse(user_list, safe=False)
def faculty_all_attendance(request):
    # Add logic to fetch overall attendance data
    return render(request, 'finder.html')








from django.shortcuts import render, redirect
from .models import Subject, FacultyCode, Submission

def get_subjectss(branch, year):
    return Subject.objects.filter(branch=branch, year=year).values_list('name', flat=True)

from django.shortcuts import render, redirect, get_object_or_404

def overall_attendance_user(request, username):
    if request.user.is_authenticated:
        # Fetch the selected user's details; handle possible DoesNotExist exception
        selected_user = CustomUser.objects.get(username=username)
        
        # Fetch the user's branch, year, and section from their profile
        user_branch = selected_user.branch
        user_year = selected_user.year
        user_section = selected_user.section

        # Get subjects based on the selected user's branch and year
        subjects = get_subjectss(user_branch, user_year)

        # Initialize variables for overall calculation
        total_present_overall = 0
        total_absent_overall = 0
        total_codes_overall = 0

        # Initialize a dictionary to store subject attendance data
        subject_data = {subject: {'present': 0, 'absent': 0, 'total_codes': 0, 'present_percentage': 0, 'absent_percentage': 0} for subject in subjects}

        for subject in subjects:
            # Get the total number of codes generated by the faculty for the selected user's branch, year, section, and subject
            total_codes = FacultyCode.objects.filter(branch=user_branch, year=user_year, section=user_section, subject=subject).count()

            # Get the number of codes submitted by the selected user for the subject
            submitted_codes = Submission.objects.filter(user=selected_user, branch=user_branch, year=user_year, section=user_section, subject=subject).count()

            # Calculate the number of presents and absents
            present = submitted_codes
            absent = total_codes - submitted_codes

            # Update overall totals
            total_present_overall += present
            total_absent_overall += absent
            total_codes_overall += total_codes

            # Calculate present and absent percentages (ensure no division by zero)
            if total_codes > 0:
                present_percentage = round((present / total_codes) * 100)
                absent_percentage = round((absent / total_codes) * 100)
            else:
                present_percentage = absent_percentage = 0

            # Update the subject data
            subject_data[subject]['total_codes'] = total_codes
            subject_data[subject]['present'] = present
            subject_data[subject]['absent'] = absent
            subject_data[subject]['present_percentage'] = present_percentage
            subject_data[subject]['absent_percentage'] = absent_percentage

        # Calculate overall percentage for all subjects
        if total_codes_overall > 0:
            overall_present_percentage = round((total_present_overall / total_codes_overall) * 100)
        else:
            overall_present_percentage = 0

        context = {
            'subject_data': subject_data,
            'overall_present_percentage': overall_present_percentage,
            'total_present': total_present_overall,
            'total_absent': total_absent_overall,
            'total_codes_overall': total_present_overall + total_absent_overall,
            'username': username  # Pass the username to the template
        }

        return render(request, 'OverallAttendance1.html', context)
    else:
        return redirect('login')  # Redirect to login if not authenticated

#FacultyTime table
# views.py
from django.shortcuts import render, redirect
from datetime import datetime
from .models import FacultyTimetable

def faculty_timetable(request):
    if request.user.is_authenticated:
        # Get the current day of the week (0=Monday, 6=Sunday)
        current_day_index = datetime.now().weekday()  # Monday is 0, Sunday is 6
        days_of_week = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        current_day = days_of_week[current_day_index]

        # Fetch timetable data specific to the logged-in user for all days
        timetable_entries = FacultyTimetable.objects.filter(user=request.user)

        # Organize the timetable data by day
        days = { 
            'sunday': [], 
            'monday': [], 
            'tuesday': [], 
            'wednesday': [], 
            'thursday': [], 
            'friday': [], 
            'saturday': [] 
        }
        
        for entry in timetable_entries:
            day = entry.day.lower()  # Ensure the day is in lowercase for matching
            if day in days:
                days[day].append({
                    'year': entry.year,
                    'section': entry.section,
                    'time': entry.time,
                })

        return render(request, 'FacultyTimetable.html', {'days': days, 'current_day': current_day})

    # Redirect to login if not authenticated
    return redirect('login')  # Change this to your actual login URL name if needed



#testing
from django.shortcuts import render
from .models import FacultyCode, Submission
from django.db.models import Count, Q

def student_home(request):
    user = request.user
    branch = user.branch  # Assuming these fields exist in the user model
    year = user.year      # Adjust accordingly
    section = user.section

    # Get all codes generated for the user's branch, year, and section
    total_codes = FacultyCode.objects.filter(
        branch=branch,
        year=year,
        section=section
    ).count()

    # Get total submissions that match the user's branch, year, and section
    total_present = Submission.objects.filter(
        branch=branch,
        year=year,
        section=section,
        user=user,  # Filter submissions by the logged-in user
        is_present=True
    ).count()

    
    overall_present_percentage = round(
        (total_present / total_codes * 100) if total_codes > 0 else 0
    )

    context = {
        'total_present': total_present,
        'total_codes_overall': total_codes,
        'overall_present_percentage': overall_present_percentage,
        'absent':total_codes-total_present,
    }

    return render(request, 'StudentHome.html', context)  # Render StudentHome.html with the context


from django.shortcuts import render
from .models import FacultyTimetable
from datetime import datetime
 
def today_timetable(request):
    if request.user.is_authenticated:
        today_name = datetime.now().strftime('%A')
 
        # Fetch the timetable for today
        today_schedule = FacultyTimetable.objects.filter(day=today_name, user=request.user)
 
        if today_schedule.exists():
            return render(request, 'FacultyIndex.html', {
                'today_schedule': today_schedule,
                'today_name': today_name,
                'message': '',  # No message if there are classes
            })
        else:
            return render(request, 'FacultyIndex.html', {
                'today_schedule': [],
                'today_name': today_name,
                'message': 'No classes scheduled for today.',  # Message for no classes
            })
    else:
        return render(request, 'FacultyIndex.html', {
            'today_schedule': [],
            'today_name': 'Unknown',
            'message': 'Please log in to see your timetable.',  # Message for unauthenticated user
        })
import json
from django.http import JsonResponse

from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Submission, FacultyCode  # Import FacultyCode model
from django.contrib.auth import get_user_model

User = get_user_model()

@csrf_exempt  
@csrf_exempt

def save_submission(request):
    try:
        data = json.loads(request.body)
        username = data['username']
        unique_code = data['unique_code']
        subject_name = data['subject']

        # Retrieve the user based on the username
        user = get_object_or_404(User, username=username)
        faculty_code_instance = get_object_or_404(FacultyCode, code=unique_code)
        branch = user.branch  
        year = user.year      
        section = user.section  

        date_submitted = faculty_code_instance.generated_at

        # Check if submission already exists for the user
        existing_submission = Submission.objects.filter(
            user=user,
            date_submitted__date=date_submitted.date(),
            unique_code=unique_code,
            subject=subject_name
        ).first()

        if existing_submission:
            return JsonResponse({'status': 'error', 'message': 'Submission already exists for this user on this date.'}, status=400)

        # Create a new submission with details from the user
        submission = Submission(
            user=user,
            unique_code=unique_code,
            subject=subject_name,
            branch=branch,       
            year=year,           
            section=section,     
            date_submitted=date_submitted
        )
        submission.save() 

        return JsonResponse({'status': 'success', 'submission_id': submission.id})
    
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User does not exist.'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


