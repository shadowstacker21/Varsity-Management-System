from django.db import models
from datetime import date,datetime
from django.core.exceptions import ValidationError
# Create your models here.
class school(models.Model):
    SCHOOL_OWNERSHIP = (
    ("Government", "Government"),
    ("Private", "Private"),
   )
    name=models.CharField(max_length=100)
    address=models.CharField(max_length=200)
    school_ownership = models.CharField(max_length=25,choices=SCHOOL_OWNERSHIP,blank=True,null=True)
    mission=models.TextField(blank=True,null=True)
    vision=models.TextField(blank=True,null=True)
    telephone=models.CharField(max_length=20,blank=True)
    school_email=models.EmailField(blank=True,null=True)
    school_logo=models.ImageField(upload_to='school_info',blank=True,null=True)
    def __str__(self):
        return self.name
    class Meta:
        ordering=['name']

class Day(models.Model):
    DAY_CHOICES = (
        ('Mon', "Monday"),
        ('Tue', "Tuesday"),
        ('Wed', "Wednesday"),
        ('Thus', "Thursday"),
        ('Fri', "Friday"),
        ('Sat', "Saturday"),
        ('Sun', "Sunday"),
    )
    day = models.CharField(max_length=10,choices=DAY_CHOICES)

    def __str__(self):
        return (
            self.get_day_display()
        ) 
    class Meta:
        ordering = ("day",)

class AcademicYear(models.Model):
    name=models.CharField(max_length=200)
    start_date=models.DateField()
    end_date=models.DateField(blank=True,null=True)
    active_year=models.BooleanField(
        help_text="This is the current school year"
    )
    class Meta:
        ordering=('-start_date',)

    def __str__(self):
        return self.name
    
    @property
    def status(self):
        now_=date.today()
        if self.active_year:
            return 'active'
        elif self.start_date<=now_<=self.end_date:
            return 'pending'
        elif now_ > self.end_date:
            return 'ended'
        return 'unknown'
    
    def save(self,*args, **kwargs):
        if self.active_year:
            AcademicYear.objects.exclude(pk=self.pk).update(active_year=False)

        super(AcademicYear,self).save(*args, **kwargs)

    def clean(self):
        if self.end_date and self.start_date > self.end_date:
            raise ValidationError("End date must be after start date.")


class Term(models.Model):
    name = models.CharField(max_length=50)
    academic_year = models.ForeignKey(
        AcademicYear,on_delete=models.CASCADE,related_name='terms'
    )
    default_term_fee = models.DecimalField(
        max_digits=10, decimal_places=2, default=312500
    )
    start_date=models.DateField()
    end_date=models.DateField()

    def __str__(self):
        return f'{self.name} - {self.academic_year.name}'


class SchoolEvent(models.Model):
    EVENT_TYPE_CHOICES = [
        ("exam", "Examination Period"),
        ("graduation", "Graduation Day"),
        ("holiday", "Holiday"),
        ("leave", "Student Leave"),
        ("other", "Other Event"),
    ]

    term = models.ForeignKey(
        "Term",
        on_delete=models.CASCADE,
        related_name="events",
        help_text="The term this event belongs to",
    )
    name = models.CharField(
        max_length=255, help_text="Name of the event (e.g., Midterm Exams, Eid Holiday)"
    )
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(
        blank=True, help_text="Optional details about the event"
    )

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return f"{self.name} ({self.term.name} - {self.term.academic_year.name})"

    def clean(self):
        if self.end_date and self.start_date > self.end_date:
            raise ValidationError("End date must be after start date.")
        if not (self.term.start_date <= self.start_date <= self.term.end_date):
            raise ValidationError("Start date must be within the term's duration.")
        if self.end_date and not (
            self.term.start_date <= self.end_date <= self.term.end_date
        ):
            raise ValidationError("End date must be within the term's duration.")
