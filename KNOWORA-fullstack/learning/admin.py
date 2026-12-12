from django.contrib import admin
from .models import StudentProfile,LessonProgress,AssessmentAttempt,Certificate
@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin): list_display=('display_name','user','learning_level','created_at'); search_fields=('display_name','user__username','user__email')
@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin): list_display=('user','lesson_key','completed','updated_at'); list_filter=('completed','lesson_key')
@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin): list_display=('user','score','passed','created_at'); list_filter=('passed',)
@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin): list_display=('certificate_id','display_name','user','score','issued_at','revoked'); search_fields=('certificate_id','display_name','user__username'); list_filter=('revoked',)
