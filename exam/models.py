from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from academic.models import Student,Teacher,Classroom,Subject,StudentClassEnrollment
from administration.models import AcademicYear,Term

class GradeScale(models.Model):
    """Translate grade to another like 80->A+ or 4.00"""
    
    name = models.CharField(max_length=250,unique=True)

    def __str__(self):
        return self.name
    
    def get_rule(self,grade):
        if grade is None:
            return None
        rule = self.gradescalerule.filter(
            min_grade__lte=grade,max_grade__gte=grade
        ).first()
        
        if not rule:
            raise ValidationError(f"No rule found for grade:{grade}")
        return rule
    
    def to_letter(self,grade):
        rule = self.get_rule(grade)
        if rule:
            return rule.letter_grade
        return None
    
    def to_numeric(self,grade):
        rule = self.get_rule(grade)
        if rule:
            return rule.numeric_grade
        return None




class GradeScaleRule(models.Model):
    """Rules for a grade scale"""
    min_grade = models.DecimalField(max_digits=5,decimal_places=2)
    max_grade = models.DecimalField(max_digits=5,decimal_places=2)
    letter_grade = models.CharField(max_length=20,blank=True,null=True)
    numeric_grade = models.DecimalField(max_digits=5,decimal_places=2,blank=True,null=True)
    grade_scale = models.ForeignKey(GradeScale,on_delete=models.CASCADE,related_name='gradescalerule')

    class Meta:
        unique_together = ("min_grade","max_grade","grade_scale")
        indexes = [
            models.Index(fields=["min_grade","max_grade","grade_scale"])
        ]

    def __str__(self):
        return f"{self.min_grade} - {self.max_grade} {self.letter_grade} {self.numeric_grade} "
    
    def clean(self):
        """Ensure data consistency between letter grade and numeric scale"""

        if not self.letter_grade and not self.numeric_grade:
            raise ValidationError("Letter Grade or Numeric Grade must be provided")
        
        if self.letter_grade and self.numeric_grade is None:
            raise ValidationError("If a letter grade is provided, numeric grade must also be provided")
        
        if self.numeric_grade and self.letter_grade is None:
            raise ValidationError("If a numberic grade is provided, letter grade must also be provided")
        
    def save(self,*args, **kwargs):
        self.full_clean()
        if self.min_grade >= self.max_grade:
            raise ValidationError("Min grade must be less than Max grade")
        super().save(*args, **kwargs)





class ExaminationList(models.Model):
    name = models.CharField(max_length=100)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    comments = models.TextField()
    created_by = models.ForeignKey(
        Teacher,on_delete=models.CASCADE
    )
    created_on = models.DateTimeField(auto_now_add=True)

    @property
    def status(self):
        today = timezone.localdate()
        if today > self.end_date:
            return "Done"
        if self.start_date <= today <= self.end_date:
            return "Ongoing"
        return "Coming"
    
    def __str__(self):
        return self.name
    
    def clean(self):
        if self.start_date > self.end_date:
            raise ValidationError("Start date can not be later than end date.")
        super(ExaminationList,self).clean()




class MarksManagement(models.Model):
    exam_name = models.ForeignKey(
        ExaminationList,on_delete=models.CASCADE,related_name='exam_marks'
    )
    points_scored = models.FloatField()
    subject = models.ForeignKey(
        Subject,on_delete=models.CASCADE,related_name='subject_marks'
    )
    student = models.ForeignKey(
        StudentClassEnrollment,on_delete=models.CASCADE,related_name='student_marks'
    )
    created_by = models.ForeignKey(
        Teacher,on_delete=models.CASCADE,related_name='marks_entered'
    )
    date_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.exam_name} {self.student} - {self.points_scored}"
    
    def clean(self):
        if self.points_scored < 0 :
            raise ValidationError(
                f"Points score must be between subject marks"
            )
        super(MarksManagement,self).clean()



class Result(models.Model):
    student = models.ForeignKey(
        StudentClassEnrollment,on_delete=models.CASCADE
    )
    academic_year=models.ForeignKey(
        AcademicYear,on_delete=models.CASCADE
    )
    exam_name = models.ForeignKey(ExaminationList,on_delete=models.CASCADE)
    term = models.ForeignKey(
        Term,on_delete=models.CASCADE
    )
    gpa = models.FloatField(null=True)
    grade_scale = models.ForeignKey(
        GradeScale,on_delete=models.SET_NULL,
        null=True,blank=True
    )


    class Meta:
        unique_together = ('student','academic_year','term')

    def get_letter_grade(self):
        """Return letter grade from GPA using GradeScale."""
        if self.grade_scale and self.gpa is not None:
            return self.grade_scale.to_letter(self.gpa)
        return None
    
    

    def __str__(self):
        return f'{self.student}'
    
    def clean(self):
        if self.gpa is not None and (self.gpa < 0 or self.gpa >4):
            raise ValidationError("GPA must be between 0.00 to 4.00")
