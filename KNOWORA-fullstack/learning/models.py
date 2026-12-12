import uuid
from django.conf import settings
from django.db import models

LEVELS = [('Class 8–10','Class 8–10'),('Class 11–12','Class 11–12'),('College / Adult','College / Adult')]
class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    display_name = models.CharField(max_length=40)
    learning_level = models.CharField(max_length=30, choices=LEVELS)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.display_name

class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson_key = models.CharField(max_length=50)
    completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','lesson_key'], name='unique_student_lesson')]

class AssessmentAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assessment_attempts')
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField(default=5)
    passed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Certificate(models.Model):
    certificate_id = models.CharField(max_length=36, unique=True, editable=False)
    verification_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='certificates')
    display_name = models.CharField(max_length=40)
    learning_level = models.CharField(max_length=30)
    score = models.PositiveSmallIntegerField()
    issued_at = models.DateTimeField(auto_now_add=True)
    revoked = models.BooleanField(default=False)
    def save(self,*args,**kwargs):
        if not self.certificate_id: self.certificate_id='KNW-'+uuid.uuid4().hex.upper()
        super().save(*args,**kwargs)
    def __str__(self): return self.certificate_id
