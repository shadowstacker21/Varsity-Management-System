from django.db import models
from academic.models import Student,Teacher,Subject
# Create your models here.


class TeacherAttendance(models.Model):
    STATUS_CHOICES=(
        ('P','Present'),
        ('A','Absent'),
        ('L','Late')
    )
    teacher=models.ForeignKey(Teacher,on_delete=models.CASCADE,blank=True)
    date = models.DateField(blank=True,null=True)
    status=models.CharField(max_length=10,choices=STATUS_CHOICES)

    class Meta:
        unique_together = (('teacher','date'),)
        ordering = ('-date','teacher')
    
    def __str__(self):
        return f'{self.teacher} - {self.date} {self.status}'
    


class StudentAttendance(models.Model):
    STATUS_CHOICES=(
        ('P','Present'),
        ('A','Absent'),
        ('L','Late')
    )
    student = models.ForeignKey(
        Student,on_delete=models.CASCADE
    )
    date = models.DateField(blank=True,null=True)
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)
    status = models.CharField(max_length=12,choices=STATUS_CHOICES)

    class Meta:
        unique_together = (('student','date','subject'),)
        ordering=('-date','student','subject')

    def __str__(self):
        return  f'{self.student} - {self.date} {self.status}'

