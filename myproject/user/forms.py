from django import forms
from django.contrib.auth.models import User
from .models import Profile

# Registration Form
class RegistrationForm(forms.ModelForm):
    password = forms.CharField(label="Password",min_length=8, widget=forms.PasswordInput(attrs={'class' : 'w-full', 'placeholder' : 'Password...', 'required': True}))
    confirm_password = forms.CharField(label="Confirm Password",min_length=8, widget=forms.PasswordInput(attrs={'class' : 'w-full', 'placeholder' : 'Confirm Password...', 'required': True}))
    is_active = forms.BooleanField(required=False, initial=True)
    is_staff = forms.BooleanField(required=False)
    is_superuser = forms.BooleanField(required=False)
    class Meta:
        model = User
        fields = ['username', 'email']
        labels = {
            'username' : 'Username',
            'email' : 'Email Address',
        }
        widgets = {
            'username' : forms.TextInput(attrs={'class' : 'w-full', 'placeholder' : 'Enter Username...', 'required': True}),
            'email' : forms.EmailInput(attrs={'class' : 'w-full', 'placeholder' : 'Enter Email Address...', 'required': True}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

# User Profile

class UserProfileForm(forms.ModelForm):
    username = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your username...',
            'class': 'form-control'
        }),
        label= 'Username'
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your first name...',
            'class': 'form-control'
        }),
        label='First name'
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your last name...',
            'class': 'form-control'
        }),
        label='Last name'
    )

    class Meta:
        model = Profile
        fields = ['username', 'first_name', 'last_name', 'mobile_number', 'image']
        labels = {
            'mobile_number': 'Mobile No.',
            'image': 'Profile Image',
        }
        widgets = {
            'mobile_number': forms.TextInput(attrs={
                'placeholder': 'Enter your mobile number...',
                'class': 'form-control'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control-file',
                'accept': 'image/*'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if hasattr(self.instance, 'user') and self.instance.user:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.exclude(pk=self.instance.user.pk).filter(username=username).exists():
            raise forms.ValidationError("This username is already taken. Add another one.")
        return username
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.username = self.cleaned_data['username']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            profile.save()
        return profile

# Forget password form
class ForgetPasswordEmailForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(
        attrs={
            'class' : 'w-full',
            'placeholder' : 'Enter a valid username...',
            'required': True
            }))
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('Enter a valid username...')
        return username 
    
# To get the otp in a form
class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6, 
        min_length=6,
        widget=forms.TextInput(attrs={
            'placeholder' : 'Enter an OTP...',
            'class' : 'w-full',
            'maxlength': '6',
            'inputmode': 'numeric',
            'pattern': '[0-9]{6}',
            'required': True
            }),
        error_messages={
            'required': 'Please enter the OTP',
            'min_length': 'OTP must be exactly 6 digits',
        })

    def clean_otp(self):
        otp = self.cleaned_data.get('otp', '')
        if len(otp) != 6:
            raise forms.ValidationError('OTP must be exactly 6 digits')
        return otp

# Password Reset Form
class ResetPassword(forms.Form):
    new_password = forms.CharField(
        min_length=8, 
        widget=forms.PasswordInput(attrs={
            'class' : 'w-full',
            'required': True,
        }))
    confirm_new_password = forms.CharField(min_length=8, widget=forms.PasswordInput(attrs={'class' : 'w-full', 'required': True}))

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_new_password = cleaned_data.get('confirm_new_password')

        if new_password and confirm_new_password and new_password != confirm_new_password:
            raise forms.ValidationError('Passwords do not match')
        return cleaned_data