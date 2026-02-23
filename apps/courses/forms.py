from django import forms
import datetime
from .models import Course, Enrollment, CourseSchedule

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['course_code', 'course_name', 'credit', 'department', 'teacher']

class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'course', 'semester', 'academic_year']
        widgets = {
            'academic_year': forms.TextInput(attrs={
                'placeholder': 'yy/mm/dd-yy/mm/dd',
            }),
        }
        help_texts = {
            'academic_year': 'Format: yy/mm/dd-yy/mm/dd',
        }

class CourseScheduleForm(forms.ModelForm):

    TIME_SLOTS = [

        ('', '--- Select a Time Slot ---'),

        ('07:00-10:00', '07:00 AM - 10:00 AM'),

        ('10:30-13:30', '10:30 AM - 01:30 PM'),

        ('14:00-17:00', '02:00 PM - 05:00 PM'),

        ('17:30-20:30', '05:30 PM - 08:30 PM'),

        ('custom', 'Custom Time...'),

    ]
    time_slot = forms.ChoiceField(choices=TIME_SLOTS, required=False, label="Predefined Time Slot")

    start_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False)

    end_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False)



    class Meta:

        model = CourseSchedule

        fields = ['course', 'day_of_week', 'time_slot', 'start_time', 'end_time']



    def clean(self):
        cleaned_data = super().clean()
        time_slot = cleaned_data.get('time_slot')
        course = cleaned_data.get('course')
        day_of_week = cleaned_data.get('day_of_week')
        
        if time_slot and time_slot != 'custom':
            try:
                start_str, end_str = time_slot.split('-')
                # Convert to time objects for consistency and validation
                cleaned_data['start_time'] = datetime.datetime.strptime(start_str, '%H:%M').time()
                cleaned_data['end_time'] = datetime.datetime.strptime(end_str, '%H:%M').time()
            except ValueError:
                pass
        
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if not start_time or not end_time:
            raise forms.ValidationError("Please select a time slot or enter custom start and end times.")

        # 1. Validation: Exact 3 Hours Duration
        if start_time and end_time:
            dummy_date = datetime.date.today()
            dt_start = datetime.datetime.combine(dummy_date, start_time)
            dt_end = datetime.datetime.combine(dummy_date, end_time)
            
            if dt_end < dt_start:
                dt_end += datetime.timedelta(days=1)
                
            duration = dt_end - dt_start
            # 3 hours = 10800 seconds
            if duration.total_seconds() != 10800:
                 raise forms.ValidationError("Each session must be exactly 3 hours long.")
        if day_of_week is not None and start_time and end_time:
          
            overlapping_schedules = CourseSchedule.objects.filter(
                day_of_week=day_of_week,
                start_time__lt=end_time,
                end_time__gt=start_time
            )
            
            if self.instance.pk:
                overlapping_schedules = overlapping_schedules.exclude(pk=self.instance.pk)
            
            if overlapping_schedules.exists():
                existing = overlapping_schedules.first()
                conflict_course = existing.course.course_name
                days_dict = dict(CourseSchedule.DAYS_OF_WEEK)
                day_name = days_dict.get(int(day_of_week), "Selected day")
                
                raise forms.ValidationError(
                    f"Time conflict on {day_name}: '{conflict_course}' is already scheduled from "
                    f"{existing.start_time.strftime('%H:%M')} to {existing.end_time.strftime('%H:%M')}."
                )

        return cleaned_data
