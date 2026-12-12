import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models
class Migration(migrations.Migration):
    initial=True
    dependencies=[migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
      migrations.CreateModel(name='StudentProfile',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('display_name',models.CharField(max_length=40)),('learning_level',models.CharField(choices=[('Class 8–10','Class 8–10'),('Class 11–12','Class 11–12'),('College / Adult','College / Adult')],max_length=30)),('created_at',models.DateTimeField(auto_now_add=True)),('user',models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,related_name='student_profile',to=settings.AUTH_USER_MODEL))]),
      migrations.CreateModel(name='LessonProgress',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('lesson_key',models.CharField(max_length=50)),('completed',models.BooleanField(default=False)),('updated_at',models.DateTimeField(auto_now=True)),('user',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='lesson_progress',to=settings.AUTH_USER_MODEL))],options={'constraints':[models.UniqueConstraint(fields=('user','lesson_key'),name='unique_student_lesson')]}),
      migrations.CreateModel(name='AssessmentAttempt',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('score',models.PositiveSmallIntegerField()),('total',models.PositiveSmallIntegerField(default=5)),('passed',models.BooleanField(default=False)),('created_at',models.DateTimeField(auto_now_add=True)),('user',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='assessment_attempts',to=settings.AUTH_USER_MODEL))]),
      migrations.CreateModel(name='Certificate',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('certificate_id',models.CharField(editable=False,max_length=24,unique=True)),('verification_token',models.UUIDField(default=uuid.uuid4,editable=False,unique=True)),('display_name',models.CharField(max_length=40)),('learning_level',models.CharField(max_length=30)),('score',models.PositiveSmallIntegerField()),('issued_at',models.DateTimeField(auto_now_add=True)),('revoked',models.BooleanField(default=False)),('user',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='certificates',to=settings.AUTH_USER_MODEL))]),
    ]
