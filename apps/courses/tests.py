from django.test import TestCase
from apps.courses.forms import CourseScheduleForm
from apps.courses.models import Course, CourseSchedule
import datetime

class CourseScheduleFormTest(TestCase):
    def setUp(self):
        self.course_math = Course.objects.create(
            course_code="MATH101",
            course_name="Mathematics",
            credit=3
        )
        self.course_physics = Course.objects.create(
            course_code="PHYS101",
            course_name="Physics",
            credit=3
        )

    def test_valid_schedule_predefined(self):
        # Test using a predefined 3-hour slot
        form_data = {
            'course': self.course_math.id,
            'day_of_week': 0, # Monday
            'time_slot': '07:00-10:00'
        }
        form = CourseScheduleForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)
        schedule = form.save()
        self.assertEqual(schedule.start_time, datetime.time(7, 0))
        self.assertEqual(schedule.end_time, datetime.time(10, 0))

    def test_valid_schedule_custom(self):
        # Test using a custom 3-hour slot
        form_data = {
            'course': self.course_math.id,
            'day_of_week': 1, # Tuesday
            'time_slot': 'custom',
            'start_time': '08:00',
            'end_time': '11:00'
        }
        form = CourseScheduleForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_duration(self):
        # Test custom slot with 2 hours (invalid)
        form_data = {
            'course': self.course_math.id,
            'day_of_week': 2, # Wednesday
            'time_slot': 'custom',
            'start_time': '08:00',
            'end_time': '10:00' 
        }
        form = CourseScheduleForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("Each session must be exactly 3 hours long.", form.errors['__all__'])

    def test_schedule_overlap_constraint(self):
        # 1. Schedule Math on Monday 07:00-10:00
        CourseSchedule.objects.create(
            course=self.course_math,
            day_of_week=0, # Monday
            start_time=datetime.time(7, 0),
            end_time=datetime.time(10, 0)
        )

        # 2. Try to schedule Physics on Monday 14:00-17:00 (Different time, same day) - Should PASS
        form_data_physics = {
            'course': self.course_physics.id,
            'day_of_week': 0,
            'time_slot': '14:00-17:00'
        }
        form_physics = CourseScheduleForm(data=form_data_physics)
        self.assertTrue(form_physics.is_valid(), form_physics.errors)

        # 3. Try to schedule Physics on Monday 08:00-11:00 (Overlaps with Math 07-10) - Should FAIL
        form_data_overlap = {
            'course': self.course_physics.id,
            'day_of_week': 0,
            'time_slot': 'custom',
            'start_time': '08:00',
            'end_time': '11:00'
        }
        form_overlap = CourseScheduleForm(data=form_data_overlap)
        self.assertFalse(form_overlap.is_valid())
        self.assertTrue(any("Time conflict" in err for err in form_overlap.errors.get('__all__', [])))

        # 4. Try to schedule Math on Monday 07:00-10:00 (Exact Duplicate) - Should FAIL
        form_data_duplicate = {
            'course': self.course_math.id,
            'day_of_week': 0,
            'time_slot': '07:00-10:00'
        }
        form_duplicate = CourseScheduleForm(data=form_data_duplicate)
        self.assertFalse(form_duplicate.is_valid())
        self.assertTrue(any("Time conflict" in err for err in form_duplicate.errors.get('__all__', [])))

    def test_different_days_ok(self):
        # Math on Monday
        CourseSchedule.objects.create(
            course=self.course_math,
            day_of_week=0,
            start_time=datetime.time(7, 0),
            end_time=datetime.time(10, 0)
        )
        # Physics on Tuesday (should be OK)
        form_data = {
            'course': self.course_physics.id,
            'day_of_week': 1, # Tuesday
            'time_slot': '07:00-10:00'
        }
        form = CourseScheduleForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)