from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Attendance(models.Model):
    enrollment = models.ForeignKey(
        'courses.Enrollment',
        on_delete=models.CASCADE
    )
    date = models.DateField()

    
     
    status = models.CharField(
        max_length=10,
        choices=[
            ('Present', 'Present'),
            ('Absent', 'Absent'),
            ('Late', 'Late'),
            ('Excused', 'Excused')
        ]
    )

class AbsenceRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    enrollment = models.ForeignKey(
        'courses.Enrollment',
        on_delete=models.CASCADE,
        related_name='absence_requests'
    )
    date = models.DateField()
    time_slot = models.CharField(max_length=50, null=True, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    response_remark = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Absence Request - {self.enrollment.student.full_name} ({self.date})"