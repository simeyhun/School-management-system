from django import forms
from .models import AbsenceRequest
from apps.courses.models import Enrollment, CourseSchedule
from django.utils import timezone
class AbsenceRequestForm(forms.ModelForm):
    date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    reason = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}))
    class Meta:
        model = AbsenceRequest
        fields = ['enrollment', 'date', 'reason']
    def __init__(self, *args, **kwargs):
        student = kwargs.pop('student', None)
        super().__init__(*args, **kwargs)
        # Default date to today and prevent past dates
        today = timezone.now().date()
        self.fields['date'].initial = today
        self.fields['date'].widget.attrs['min'] = today.isoformat()

        if student:
            # Show all enrollments for the student
            self.fields['enrollment'].queryset = Enrollment.objects.filter(
                student=student
            )
            self.fields['enrollment'].label_from_instance = lambda obj: f"{obj.course.course_name} ({obj.course.course_code})"
            self.fields['enrollment'].empty_label = "Select a course"
    def clean(self):
        cleaned_data = super().clean()
        enrollment = cleaned_data.get('enrollment')
        date = cleaned_data.get('date')

        if enrollment and date:
            # 1. Past date check
            if date < timezone.now().date():
                raise forms.ValidationError("You cannot request an absence for a past date.")

            # 2. Schedule day match check
            day_of_week = date.weekday()  # 0=Monday
            schedules = CourseSchedule.objects.filter(course=enrollment.course, day_of_week=day_of_week)
            
            if not schedules.exists():
                raise forms.ValidationError(
                    f"Invalid Date: This course is not scheduled on {date.strftime('%A')}."
                )
            else:
                # Capture the specific time slot for this session
                schedule = schedules.first()
                cleaned_data['time_slot'] = f"{schedule.start_time.strftime('%I:%M %p')} - {schedule.end_time.strftime('%I:%M %p')}"
                
        return cleaned_data
    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.time_slot = self.cleaned_data.get('time_slot')
        if commit:
            instance.save()
        return instance