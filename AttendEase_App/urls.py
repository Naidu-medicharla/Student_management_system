# urls.py
from django.urls import path
from . import views 

urlpatterns = [
    path('', views.home, name='home'),
    
    path('api/login/', views.LoginView.as_view(), name='login'),
    path('api/user/', views.UserDetailView.as_view(), name='user_detail'),
    # path('student/login/', views.student_login, name='student_login'),
    # path('faculty/login/', views.faculty_login, name='faculty_login'),
    path('student/home/', views.student_home, name='student_home'),
    path('faculty/home/', views.faculty_home, name='faculty_home'),
    path('attendance/', views.attendance, name='attendance'),
    path('faculty/index/', views.faculty_index, name='faculty_index'),
    
    # path('password_change/', views.password_change, name='password_change'),
    path('logout/', views.logout_view, name='logout'),
    # Forgot password
   
    path('upload_photo_student/', views.upload_photo_std, name='upload_photo_std'),  
    path('upload_photo_faculty/', views.upload_photo_fac, name='upload_photo_fac'),  
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/<str:username>/', views.verify_otp, name='verify_otp'),  # Capture username
    path('reset-password/<str:username>/', views.reset_password, name='reset_password'),  # Capture username

    path('change-password/<str:username>/', views.change_password, name='change_password'),
    
    path('student_view/', views.student_view, name='student_view'), 
    path('faculty/view/', views.faculty_view, name='faculty_view'), 
   
    path('get_subjects/<int:year>/', views.get_subjects, name='get_subjects'),

    path('get_subjects/', views.get_subjects, name='get_subjects'),
    path('get_user_branch/', views.get_user_branch, name='get_user_branch'),
    
#test code
       
    path('submit_code/', views.submit_code, name='submit_code'),
    path('generate_code/', views.generate_code, name='generate_code'),

    path('check-attendance/<str:date>/', views.check_attendance, name='check_attendance'),

    path('faculty-check-attendance/', views.faculty_check_attendance, name='faculty-check-attendance'),

   






     path('overall_attendance/', views.overall_attendance, name='overall_attendance'),
     path('get_subjectss/', views.get_subjectss, name='get_subjectss'),
     path('timetable/', views.timetable, name='timetable'),
     path('get-subjectsss/', views.get_subjects, name='get_subjectsss'),
     path('get-year/', views.get_year_by_subject, name='get_year_by_subject'),
     path('remove-submission/', views.remove_submission, name='remove_submission'),
     path('get-users', views.get_users, name='get_users'),
     path('finder/', views.faculty_all_attendance, name='faculty_all_attendance'), 
     
     path('overall-attendance/<str:username>/', views.overall_attendance_user, name='overall_attendance_user'),
    


    path('faculty/timetable/', views.today_timetable, name='today_timetable'),
     path('faculty-timetable/', views.faculty_timetable, name='faculty_timetable'), 
     


     path('save-submission/', views.save_submission, name='save_submission'),
    

    
]