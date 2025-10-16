from django.db import models
from django.contrib.auth.models import AbstractUser
from users.managers import CustomUserManager
from django.utils import timezone
# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin','Admin'), 
        ('teacher','Teacher'),
        ('student','Student'),
        ('parent','Parent'),
        ('accountant','Accountant')
    )
    username = None
    profile_picture = models.ImageField('image',upload_to='profile_pictures/')
    email = models.EmailField(unique=True)
    address = models.TextField(blank=True,null=True)
    phone_number = models.CharField(max_length=15,blank=True,null=True)
    role = models.CharField(max_length=10,choices=ROLE_CHOICES,default='student')
    date_joined=models.DateTimeField(default=timezone.now)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        ordering=['email']

    def __str__(self):
        return self.email
    
   
    

class Accountant(models.Model):
    STATUS_CHOICES=(
        ('male','Male'),
        ('female','Female'),
        ('other','Other')
    )
    
    
    user=models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='accountant',
        null=True,
        blank=True
        )
    gender=models.CharField(max_length=10,choices=STATUS_CHOICES,blank=True)
    empId = models.CharField(max_length=8, null=True, blank=True, unique=True)
    salary=models.DecimalField(max_digits=10,decimal_places=2)
    unpaid_salary=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    date_of_birth=models.DateField(blank=True,null=True)
    national_id=models.CharField(max_length=100,blank=True,null=True)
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
            last_accountant=Accountant.objects.all().order_by('id').last()
            if last_accountant and last_accountant.empId:
                last_id = int(last_accountant.empId.replace("ACC",""))
                new_id=last_id+1
            else:
                new_id=1
            self.empId=f"ACC{new_id:04d}"
        super().save(*args, **kwargs)