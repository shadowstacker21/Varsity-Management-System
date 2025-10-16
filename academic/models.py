from django.db import models,transaction
from users.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError
from administration.models import AcademicYear,Term
from decimal import Decimal

# Create your models here.
class Department(models.Model):
    name=models.CharField(max_length=200,unique=True)
    order_rank = models.IntegerField(
                     blank=True,
                     null=True,
                    help_text='Rank for subject reports'
                    )
    class Meta:
        ordering=('order_rank','name')
    
    def __str__(self):
        return self.name
    

# SUbject Model
class Subject(models.Model):
    name=models.CharField(max_length=200,unique=True)
    course_code=models.CharField(max_length=20,blank=True,null=True,unique=True)
    is_selectable = models.BooleanField(
        default=False,
        help_text='Select if subject is optional'
    )
    credit=models.DecimalField(max_digits=2,decimal_places=2)
    description=models.CharField(max_length=250,blank=True)
    department = models.ForeignKey(
        Department,on_delete=models.CASCADE,blank=True,null=True
    )
    def __str__(self):
        return self.name
    class Meta:
        ordering=['course_code']

# Teacher create
class Teacher(models.Model):
    STATUS_CHOICES=(
        ('male','Male'),
        ('female','Female'),
        ('other','Other')
    )
    
    
    user=models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher',
        null=True,
        blank=True
        )
    gender=models.CharField(max_length=10,choices=STATUS_CHOICES,blank=True)
    empId = models.CharField(max_length=8, null=True, blank=True, unique=True)
    salary=models.DecimalField(max_digits=10,decimal_places=2)
    unpaid_salary=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    date_of_birth=models.DateField(blank=True,null=True)
    national_id=models.CharField(max_length=100,blank=True,null=True)
    subject_specialization=models.ManyToManyField(Subject,blank=True)
    designation=models.CharField(max_length=255,blank=True,null=True)
    inactive=models.BooleanField(default=False)
    class Meta:
        ordering=('empId',)

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}'
    @property
    def deleted(self):
        return self.inactive
    
    def update_unpaid_salary(self):
        current_month=timezone.now().month
        if self.unpaid_salary>0:
            self.unpaid_salary += self.salary
        else:
            self.unpaid_salary=(self.salary)
        self.save()

    def save(self,*args, **kwargs):
        if not self.empId:
            last_teacher_id=Teacher.objects.all().order_by('id').last()
            if last_teacher_id and last_teacher_id.empId:
                last_id = int(last_teacher_id.empId.replace("TEA",""))
                new_id=last_id+1
            else:
                new_id=1
            self.empId=f"TEA{new_id:04d}"
        super().save(*args, **kwargs)

# Class
class GradeLevel(models.Model):
    name = models.CharField(max_length=150,unique=True)

    def __str__(self):
        return self.name

class ClassLevel(models.Model):
    name = models.CharField(max_length=150,unique=True)
    grade_level=models.ForeignKey(
        GradeLevel,blank=True,null=True,on_delete=models.SET_NULL
    )

    def __str__(self):
        return self.name

class ClassYear(models.Model):
    year = models.CharField(max_length=100, unique=True, help_text="Example 2020")
    full_name = models.CharField(
        max_length=255, help_text="Example Class of 2020", blank=True
    )

    def __str__(self):
        return self.full_name
    
    def save(self, *args, **kwargs):
        if not self.full_name:
            self.full_name = f"Class of {self.year}"
        super().save(*args, **kwargs)


class ReasonLeft(models.Model):
    reaseon = models.CharField(max_length=255,blank=True)

    def __str__(self):
        return self.reaseon
    

# Subject group like science arts
class Stream(models.Model):
    name = models.CharField(max_length=50,unique=True)

    def __str__(self):
        return self.name
    

class Classroom(models.Model):
    name = models.ForeignKey(
        ClassLevel,on_delete=models.CASCADE
        ,blank=True,null=True,
        related_name='class_level'
    )
    stream = models.ForeignKey(
        Stream,on_delete=models.CASCADE,
        blank=True,null=True,
        related_name='class_stream'
    )
    class_teacher = models.ForeignKey(
        Teacher,on_delete=models.CASCADE,
        blank=True
    )
    capacity = models.PositiveIntegerField(default=40)
    occupied_sits = models.PositiveIntegerField(default=0)
    
    class Meta:
        constraints = [
        models.UniqueConstraint(fields=["name", "stream"], name="unique_classroom")
    ]
        
    def __str__(self):
        return f"{self.name} {self.stream}" if self.stream else str(self.name)
    
    @property 
    def available_sits(self):
        return self.capacity-self.occupied_sits
    
    @property
    def class_status(self):
        percentage = (self.occupied_sits/self.capacity) * 100
        return f"{percentage:.2f}%"
    def clean(self):
        if self.occupied_sits > self.capacity:
            raise ValidationError("Seat are not available")
    
    def save(self,*args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Topic(models.Model):
    name = models.CharField(max_length=255,blank=True,null=True)
    class_level=models.ForeignKey(
        ClassLevel,on_delete=models.CASCADE,blank=True,null=True
    )
    subject=models.ForeignKey(
        Subject,on_delete=models.CASCADE,blank=True,null=True
    )
    def __str__(self):
        return self.name
    

class SubTopic(models.Model):
    name=models.CharField(max_length=200,blank=True,null=True)
    topic = models.ForeignKey(
        Topic,on_delete=models.CASCADE,blank=True,null=True
    )

    def __str__(self):
        return self.name


class AllocatedSubject(models.Model):
    teacher_name=models.ForeignKey(
        Teacher,on_delete=models.CASCADE
    )
    subject=models.ForeignKey(
        Subject,on_delete=models.CASCADE,related_name='allocated_subject'
    )
    academic_year=models.ForeignKey(
        AcademicYear,on_delete=models.CASCADE
    )
    term=models.ForeignKey(
        Term,on_delete=models.SET_NULL,blank=True,null=True
    )
    class_room=models.ForeignKey(
        Classroom,on_delete=models.CASCADE,related_name='subjects'
    )
    weekly_period = models.IntegerField(help_text='Total number of periods per week')
    max_daily_period = models.IntegerField(
        default=1,
        help_text='Maximum number of period allow per day for this subject'
    )

    def __str__(self):
        return f"{self.teacher_name} - {self.subject} ({self.academic_year})"
    
    def subject_data(self):
        return list(self.subject.all())
    

#Parent details
class Parent(models.Model):
    PARENT_CHOICE = (
    ("Father", "Father"),
    ("Mother", "Mother"),
    ("Guardian", "Guardian"),
)
    GENDER_CHOICE = (
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other")
    )
    user = models.ForeignKey(
        User,on_delete=models.CASCADE,
        related_name='parent',
        blank=True,
        null=True
    ) 
    gender=models.CharField(max_length=15,choices=GENDER_CHOICE)
    date_of_birth=models.DateField(blank=True,null=True)
    parent_type=models.CharField(max_length=15,
                  choices=PARENT_CHOICE,
                  blank=True,
                  null=True   
                )
    national_id=models.CharField(max_length=100,blank=True,null=True)
    occupation=models.CharField(
        max_length=250,blank=True,null=True
    )
    monthly_income = models.FloatField(
        blank=True,null=True,
        help_text='Average monthly income'
    )
    inactive=models.BooleanField(default=False)

    class Meta:
        ordering = ['national_id']

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name}'
    

class Student(models.Model):
    RELIGION_CHOICE = (
          ("Islam", "Islam"),
          ("Christian", "Christian"), 
          ('Hindu','Hindu'),
          ('Buddhist','Buddhist'),
          ("Other", "Other")
     )

    GENDER_CHOICE = (
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other")
    )
    user = models.ForeignKey(
        User,on_delete=models.CASCADE,
        related_name='student'
    )
    class_level=models.ForeignKey(
        ClassLevel,on_delete=models.SET_NULL,
        blank=True,null=True
    )
    class_of_year = models.ForeignKey(
        ClassYear,on_delete=models.SET_NULL,null=True
    )
    reason_left=models.ForeignKey(
        ReasonLeft,blank=True,null=True,
        on_delete=models.SET_NULL
    )
    gender = models.CharField(
        max_length=15,
        choices=GENDER_CHOICE,blank=True
        ,null=True
    )
    religion = models.CharField(
        max_length=15,
        choices=RELIGION_CHOICE,
        blank=True,null=True
    )
    region=models.CharField(max_length=100,blank=True,null=True)
    city = models.CharField(max_length=200,blank=True,null=True)
    street = models.CharField(max_length=200,blank=True,null=True)
    blood_group = models.CharField(max_length=10,blank=True,null=True)
    parent_guardian = models.ForeignKey(
        Parent,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='children'
    )
    date_of_birth=models.DateField(blank=True,null=True)
    admission_date=models.DateTimeField(auto_now_add=True)
    admission_number = models.CharField(max_length=50,unique=True)
    siblings = models.ManyToManyField(
        'self',blank=True
    )
    cache_gpa = models.DecimalField(
        editable=False, max_digits=5, decimal_places=2, blank=True, null=True
    )
    
    class Meta:
        ordering = ['admission_number','admission_date']
    
    def __str__(self):
        return f"{self.admission_number} - {self.user.first_name} {self.user.last_name} - Debt: {self.history}"

    @property
    def history(self):
        """Compute all unpaid fees accross all terms"""

        return sum(
            (record.balance for record in self.debt_records.filter(is_reversed=False)),
            Decimal("0.00")
        )
    
    @property
    def total_paid(self):
        return self.payments.aggregate(total=models.Sum("amount"))['total'] or Decimal(
            '0.00'
        )
    
    def unpaid_terms(self):
        return self.debt_records.filter(is_reversed=False).exclude(
            amount_paid__gte=models.F("amount_added")
        )
    
    def save(self,*args, **kwargs):
        super().save(*args, **kwargs)
        if self.parent_guardian:
            existing_siblings=Student.objects.filter(
                parent_guardian=self.parent_guardian
            ).exclude(id=self.id)
            for sibling in existing_siblings:
                self.siblings.add(sibling)
                sibling.siblings.add(self)

    def update_debt_for_term(self,term):

        from fees.models import DebtRecord

        if not self.debt_records.filter(term=term,is_reversed=False).exists():
            DebtRecord.objects.create(
               student = self, term = term, amount_added=term.default_term_fee
            )    
    
    def reverse_debt_for_term(self,term):
        from fees.models import DebtRecord

        debt_record = self.debt_records.filter(term=term,is_reversed=False).first()
        if debt_record:
            debt_record.reverse()

    def carry_debt_new_year(self):
        current_academic_year = AcademicYear.objects.get(current=True)
        next_academic_year = AcademicYear.objects.filter(
            start_date__gt=current_academic_year.end_date
        ).first()

        if next_academic_year:
            first_term=(
                Term.objects.filter(academic__year=next_academic_year)
                .order_by("start_date")
                .first()
            )
            if first_term:
                self.update_debt_for_term(first_term)



class StudentClassEnrollment(models.Model):
    classroom = models.ForeignKey(
        Classroom,on_delete=models.CASCADE,related_name='class_students'
    )
    academic_year=models.ForeignKey(
        AcademicYear,on_delete=models.CASCADE
    )
    student=models.ForeignKey(
        Student,on_delete=models.CASCADE,
        related_name='student_classes'
    )

    @property
    def is_current_class(self):
        return self.academic_year.is_current_session
    
    def __str__(self):
        return f'Student: {self.student}, Class: {self.classroom}'
    
    def clean(self):
        if self.classroom.name != self.student.class_level:
            raise ValidationError(
                f"The classroom '{self.classroom.name}' does not match the student's class level '{self.student.class_level}'."
            )
        if not self.pk and self.classroom.occupied_sits >= self.classroom.capacity:
            raise ValidationError(
                f'The classroom {self.classroom} has reached its maximum capacity'
            )
        if(
            StudentClassEnrollment.objects.filter(
                classroom=self.classroom,
                academic_year=self.academic_year,
                student=self.student
            ).exclude(pk=self.pk).exists()
        ):
            raise ValidationError(
                f"The student {self.student} is already assigned in this class"
            )
        
        
    def update_class_table(self,increment=True):
        with transaction.atomic():
            selected_class = Classroom.objects.select_for_update().get(
                pk=self.classroom.pk
            )
            if increment:
                if selected_class.occupied_sits >= selected_class.capacity:
                    raise ValidationError(
                        "This class has no seat available"
                    )
                selected_class.occupied_sits += 1
            else:
                if selected_class.occupied_sits <= 0:
                    raise ValidationError("Negative seat number not allow")
                selected_class.occupied_sits -= 1
            
            selected_class.save()

    
    def save(self,*args, **kwargs):
        if not self.pk:
            self.update_class_table(increment=True)
        super().save(*args, **kwargs)

    def delete(self,*args, **kwargs):
        self.update_class_table(increment=False)
        super().save(*args, **kwargs)

    def delete_queryset(self,request,queryset):
        with transaction.atomic():
            for instance in queryset:
                instance.update_class_table(increment=False)
            queryset.delete()


#Hostel seat Book
class Dormitory(models.Model):
    name = models.CharField(max_length=150)
    capacity = models.PositiveIntegerField(blank=True,null=True)
    occupied_beds=models.IntegerField(blank=True,null=True)
    captain_or_manager=models.ForeignKey(
        Student,on_delete=models.CASCADE,blank=True
    )

    def __str__(self):
        return self.name
    
    def available_beds(self):
        total = self.capacity - self.occupied_beds
        if total <= 0:
            return 0
        return total
    
    def save(self,force_insert=False, force_update=False, using=None, update_fields=None):
        if (
            self.capacity is not None
            and self.occupied_beds is not None
            and self.capacity <= self.occupied_beds
        ):
            raise ValueError(
                f"All beds are already booked"
            )
        super(Dormitory,self).save(force_insert=False,
                                    force_update=False,
                                      using=None,
                                    update_fields=None)
        

class DormitoryAllocation(models.Model):
    student=models.ForeignKey(Student,on_delete=models.CASCADE)
    dormitoy = models.ForeignKey(Dormitory,on_delete=models.CASCADE)
    date_form = models.DateField(auto_now_add=True)
    date_till = models.DateField(blank=True,null=True)

    def __str__(self):
        return f"{self.student.admission_number}"
    
    @transaction.atomic
    def update_dormitory(self):
        selected_dormitory=Dormitory.objects.select_for_update().get(pk=self.dormitoy.pk)
        if selected_dormitory.available_beds()<=0:
            raise ValidationError(f"{selected_dormitory.name} has no available beds.")
        selected_dormitory.occupied_beds += 1
        selected_dormitory.save()

    def save(self,force_insert=False, force_update=False, using=None, update_fields=None):
        self.update_dormitory()
        super(DormitoryAllocation,self).save()
        




class MessageToParent(models.Model):
    """Store a message to be shown to parents for a specific amount of time."""

    message = models.TextField(help_text="Message to be shown to Parents.")
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)

    def __str__(self):
        return self.message

    def clean(self):
        """Ensure that end date is not before start date."""
        if self.end_date < self.start_date:
            raise ValidationError("End date cannot be before the start date.")
        super().clean()

    @property
    def is_active(self):
        """Check if the message is currently active."""
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date


class MessageToTeacher(models.Model):
    """Stores a message to be shown to Teachers for a specific amount of time."""

    message = models.TextField(help_text="Message to be shown to Teachers.")
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)

    def __str__(self):
        return self.message

    def clean(self):
        """Ensure that end date is not before start date."""
        if self.end_date < self.start_date:
            raise ValidationError("End date cannot be before the start date.")
        super().clean()

    @property
    def is_active(self):
        """Check if the message is currently active."""
        today = timezone.now().date()
        return self.start_date <= today <= self.end_date


    

