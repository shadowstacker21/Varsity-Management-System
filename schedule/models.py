from django.db import models
from academic.models import Classroom,Teacher,AllocatedSubject
# Create your models here.

class Period(models.Model):
    DAY_CHOICES=(
        ('Sun','Sunday'),
        ('Mon','Monday'),
        ('Tue','Tuesday'),
        ('Wed','Wednesday'),
        ('Thu','Thursday'),
        ('Fri','Friday'),
        ('Sat','Saturday')

    )
    day_of_week=models.CharField(
        max_length=10,
        choices=DAY_CHOICES
    )
    start_time=models.TimeField()
    end_time=models.TimeField()
    classroom=models.ForeignKey(
        Classroom,
        on_delete=models.CASCADE
    )
    subject=models.ForeignKey(
        AllocatedSubject,
        on_delete=models.CASCADE
    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE
    )

    class Meta:
        unique_together=("day_of_week","start_time","classroom")

    def __str__(self):
        return f"{self.classroom.name} {self.subject.subject.name} ({self.day_of_week} {self.start_time} {self.end_time})"
