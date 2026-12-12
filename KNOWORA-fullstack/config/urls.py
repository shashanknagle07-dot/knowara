from django.contrib import admin
from django.urls import path, re_path
from django.views.static import serve
from learning import views
urlpatterns = [
 path('admin/', admin.site.urls),
 path('', views.home, name='home'),
 path('api/csrf/', views.csrf, name='csrf'),
 path('api/register/', views.register, name='register'),
 path('api/login/', views.login_view, name='login'),
 path('api/logout/', views.logout_view, name='logout'),
 path('api/me/', views.me, name='me'),
 path('api/progress/', views.progress, name='progress'),
 path('api/assessment/', views.assessment, name='assessment'),
 path('api/certificate/', views.issue_certificate, name='issue_certificate'),
 path('api/verify/<str:certificate_id>/', views.verify_certificate, name='verify_certificate'),
 re_path(r'^(?P<path>.*)$', views.site_page, name='site_page'),
]
