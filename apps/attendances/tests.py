from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from apps.students.models import Student
from apps.courses.models import Course, Enrollment
from apps.departments.models import Department
from apps.teachers.models import Teacher
from apps.attendances.models import AbsenceRequest
from datetime import date

class AbsenceCancellationTests(TestCase):
    def setUp(self):
        # Create Users
        self.student_user = User.objects.create_user(username='student', password='password')
        self.other_student_user = User.objects.create_user(username='other_student', password='password')
        self.teacher_user = User.objects.create_user(username='teacher', password='password')

        # Create Department & Teacher (required for Course)
        self.dept = Department.objects.create(name="CS", code="CS101")
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            department=self.dept,
            teacher_code="T001",
            full_name="Teacher One",
            phone="1234567890"
        )

        # Create Student profiles
        self.student = Student.objects.create(
            user=self.student_user,
            student_code="S001",
            full_name="Student One",
            date_of_birth=date(2000, 1, 1),
            phone="1234567890",
            address="123 Main St"
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            student_code="S002",
            full_name="Student Two",
            date_of_birth=date(2000, 1, 1),
            phone="0987654321",
            address="456 Other St"
        )

        # Create Course & Enrollment
        self.course = Course.objects.create(course_name="Math", course_code="MTH101", department=self.dept, teacher=self.teacher, credit=3)
        self.enrollment = Enrollment.objects.create(
            student=self.student,
            course=self.course,
            semester="Spring",
            academic_year="24/01/01-25/01/01"
        )
        self.other_enrollment = Enrollment.objects.create(
            student=self.other_student,
            course=self.course,
            semester="Spring",
            academic_year="24/01/01-25/01/01"
        )

        # Create Absence Requests
        self.pending_request = AbsenceRequest.objects.create(
            enrollment=self.enrollment,
            date=date.today(),
            reason="Sick",
            status='pending'
        )
        self.approved_request = AbsenceRequest.objects.create(
            enrollment=self.enrollment,
            date=date.today(),
            reason="Sick",
            status='approved'
        )
        self.other_request = AbsenceRequest.objects.create(
            enrollment=self.other_enrollment,
            date=date.today(),
            reason="Sick",
            status='pending'
        )

        self.client = Client()

    def test_cancel_pending_request(self):
        self.client.login(username='student', password='password')
        url = reverse('attendances:student_cancel_absence', args=[self.pending_request.id])
        response = self.client.post(url)
        
        # Should redirect
        self.assertEqual(response.status_code, 302)
        
        # Should be deleted
        self.assertFalse(AbsenceRequest.objects.filter(id=self.pending_request.id).exists())

    def test_cancel_approved_request_fails(self):
        self.client.login(username='student', password='password')
        url = reverse('attendances:student_cancel_absence', args=[self.approved_request.id])
        response = self.client.post(url)
        
        # Should redirect (with error message)
        self.assertEqual(response.status_code, 302)
        
        # Should NOT be deleted
        self.assertTrue(AbsenceRequest.objects.filter(id=self.approved_request.id).exists())

    def test_cancel_other_student_request_fails(self):
        self.client.login(username='student', password='password')
        url = reverse('attendances:student_cancel_absence', args=[self.other_request.id])
        response = self.client.post(url)
        
        # Should return 404 because get_object_or_404 filters by student
        self.assertEqual(response.status_code, 404)
        
        # Should NOT be deleted
        self.assertTrue(AbsenceRequest.objects.filter(id=self.other_request.id).exists())

    def test_cancel_via_get_fails(self):
        # Should assume POST only logic from my view implementation?
        # My view: if request.method == "POST": ... else: return redirect ...
        # So GET will just redirect without doing anything.
        self.client.login(username='student', password='password')
        url = reverse('attendances:student_cancel_absence', args=[self.pending_request.id])
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 302)
        # Should NOT be deleted
        self.assertTrue(AbsenceRequest.objects.filter(id=self.pending_request.id).exists())