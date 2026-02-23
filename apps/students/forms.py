from django import forms
from django.contrib.auth.models import User
from .models import Student
from apps.accounts.models import Profile

class StudentForm(forms.ModelForm):
    username = forms.CharField(max_length=150, help_text="Required. 150 characters or fewer.")
    password = forms.CharField(widget=forms.PasswordInput)
    email = forms.EmailField()

    class Meta:
        model = Student
        fields = ['student_code', 'full_name', 'gender', 'date_of_birth', 'phone', 'address']
        labels = {
            'student_code': 'Student Id',
        }
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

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
        
        # 2. Update Profile role just in case (though signal defaults to 'student')
        profile, created = Profile.objects.get_or_create(user=user)
        profile.role = 'student'
        profile.save()

        # 3. Create Student linked to User
        student = super().save(commit=False)
        student.user = user
        if commit:
            student.save()
        return student

class StudentEditForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = Student
        fields = ['student_code', 'full_name', 'gender', 'date_of_birth', 'phone', 'address']
        labels = {
            'student_code': 'Student Id',
        }
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        student = super().save(commit=False)
        if commit:
            student.save()
            # Update User email
            if student.user:
                student.user.email = self.cleaned_data['email']
                student.user.save()
        return student
