from django import forms
from django.contrib.auth.models import User
from .models import Teacher
from apps.accounts.models import Profile

class TeacherForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    email = forms.EmailField()

    class Meta:
        model = Teacher
        fields = ['teacher_code', 'full_name', 'department', 'phone']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("A user with that username already exists.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

    def save(self, commit=True):
        # 1. Create User (Signal will trigger and create Profile with role='student')
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
            email=self.cleaned_data['email']
        )
        
        # 2. Update Profile to role='teacher'
        profile, created = Profile.objects.get_or_create(user=user)
        profile.role = 'teacher'
        profile.save()

        teacher = super().save(commit=False)
        teacher.user = user
        if commit:
            teacher.save()
        return teacher

class TeacherEditForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = Teacher
        fields = ['teacher_code', 'full_name', 'department', 'phone']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        teacher = super().save(commit=False)
        if commit:
            teacher.save()
            # Update User email
            if teacher.user:
                teacher.user.email = self.cleaned_data['email']
                teacher.user.save()
        return teacher
