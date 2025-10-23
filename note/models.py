from django.db import models
from academic.models import Teacher,Student,SubTopic
from users.models import User
# Create your models here.

class Assignment(models.Model):
    title = models.CharField(max_length=50)
    teacher=models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.title
    

class GradeAssignment(models.Model):
    student=models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )
    assignment=models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE
    )
    grade = models.FloatField()

    def __str__(self):
        return f"{self.student.first_name} {self.student.last_name}"

class Choice(models.Model):
    title = models.CharField(max_length=50,blank=True,null=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    question = models.CharField(max_length=200)
    choices = models.ManyToManyField(Choice)
    answer = models.ForeignKey(
        Choice,on_delete=models.CASCADE,
        related_name='answer',
        blank=True,null=True
    )
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='question',
        blank=True,
        null=True
    )
    order = models.SmallIntegerField()

    def __str__(self):
        return self.question
    

class SpecificExplanation(models.Model):
    sub_topic = models.ForeignKey(
        SubTopic,
        on_delete=models.CASCADE,
        blank=True,null=True
    )
    content = models.CharField(max_length=250,blank=True,null=True)
    explanation = models.TextField(blank=True,null=True)
    examples = models.ManyToManyField(
        Question,blank=True,null=True
    )

    def __str__(self):
        return f"{self.content} {self.sub_topic}"
    

class Concept(models.Model):
    sub_topic = models.ForeignKey(
        SubTopic,
        on_delete=models.CASCADE,
        blank=True,null=True
    )
    content = models.CharField(max_length=250,blank=True,null=True)
    explanation = models.TextField(blank=True,null=True)
    image = models.ImageField(
        upload_to='concept_images',
        blank=True,null=True
    )
    list_of_explanation = models.ManyToManyField(
        SpecificExplanation,
        blank=True,null=True
    )

    def __str__(self):
        return f"{self.content} {self.sub_topic}"
    

class Note(models.Model):
    sub_topic = models.ForeignKey(
        SubTopic,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    notes = models.ManyToManyField(
        Concept,
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.sub_topic}"
