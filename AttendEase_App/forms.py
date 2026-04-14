from django import forms

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))

class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(max_length=254)

class OTPForm(forms.Form):
    otp = forms.CharField(max_length=6)
    new_password = forms.CharField(widget=forms.PasswordInput())
# forms.py

from .models import CustomUser

class ProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['profile_photo']

# from django import forms
# from django.contrib.auth.forms import PasswordChangeForm
# from django.core.exceptions import ValidationError

# class CustomPasswordChangeForm(PasswordChangeForm):
#     new_password2 = forms.CharField(
#         label="Confirm New Password",
#         widget=forms.PasswordInput,
#         strip=False,
#     )

#     def clean(self):
#         cleaned_data = super().clean()
#         new_password1 = cleaned_data.get("new_password1")
#         new_password2 = cleaned_data.get("new_password2")
#         old_password = cleaned_data.get("old_password")

#         # Check if new password and confirm password match
#         if new_password1 and new_password2 and new_password1 != new_password2:
#             self.add_error('new_password2', "The two password fields didn’t match.")

#         # Ensure new password is different from old password
#         if new_password1 and old_password and new_password1 == old_password:
#             self.add_error('new_password1', "The new password cannot be the same as the old password.")

#         return cleaned_data




