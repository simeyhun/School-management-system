from django.db import models

# Create your models here.
class Grade(models.Model):
    enrollment = models.OneToOneField(
        'courses.Enrollment',
        on_delete=models.CASCADE
    )
    midterm_score = models.FloatField()
    final_score = models.FloatField()
    total_score = models.FloatField()
    grade_letter = models.CharField(max_length=2)
    gpa = models.FloatField()
