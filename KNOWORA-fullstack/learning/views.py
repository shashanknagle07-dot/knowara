import json
from functools import wraps
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import IntegrityError, transaction
from django.http import JsonResponse, HttpResponse, Http404
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.staticfiles import finders
from .models import StudentProfile, LessonProgress, AssessmentAttempt, Certificate
User=get_user_model()
LESSONS={'body-literacy':'Body literacy','feelings-relationships':'Feelings & relationships','consent-boundaries':'Consent & boundaries','digital-safety':'Digital & personal safety'}
QUESTIONS=[
 {'q':'Which statement best describes puberty?','a':['It happens at exactly the same age for everyone.','It is a gradual process and timing varies from person to person.','It only changes physical appearance.'],'c':1},
 {'q':'What makes consent valid?','a':['Silence','Pressure from a partner','A freely given, informed and ongoing agreement'],'c':2},
 {'q':'Someone can withdraw consent…','a':['Only before an activity starts.','At any time.','Only if they give a reason.'],'c':1},
 {'q':'You receive a threatening message asking for a private image. What is a safer response?','a':['Send it to stop the threat.','Do not comply; preserve evidence and seek trusted help.','Forward the message publicly.'],'c':1},
 {'q':'Where should you seek personal medical advice?','a':['An unverified social media account.','A qualified healthcare professional or trusted health service.','A random online comment.'],'c':1},
]
def payload(request):
    try: return json.loads(request.body or '{}')
    except (ValueError,UnicodeDecodeError): return None
def err(message,status=400): return JsonResponse({'ok':False,'error':message},status=status)
def auth_required(fn):
    @wraps(fn)
    def inner(request,*a,**kw):
        if not request.user.is_authenticated: return err('Please sign in to continue.',401)
        return fn(request,*a,**kw)
    return inner
@ensure_csrf_cookie
@require_GET
def csrf(request): return JsonResponse({'ok':True,'csrfToken':get_token(request)})
def home(request): return redirect('/index.html')
def site_page(request,path):
    if not path: path='index.html'
    if '..' in path or path.startswith('/'): raise Http404
    full=finders.find('site/'+path)
    if not full: raise Http404
    from django.views.static import serve
    return serve(request,path,document_root=str(__import__('pathlib').Path(full).parent))
@require_POST
def register(request):
    d=payload(request)
    if d is None: return err('Invalid request body.')
    username=str(d.get('username','')).strip().lower(); email=str(d.get('email','')).strip().lower()
    display=str(d.get('display_name','')).strip(); level=d.get('learning_level'); password=d.get('password','')
    if not username or len(username)>150 or not display or len(display)>40: return err('Enter a username and display name (up to 40 characters).')
    if level not in dict(StudentProfile.LEVELS): return err('Choose a valid learning level.')
    if not isinstance(password,str): return err('Enter a valid password.')
    try:
        UnicodeUsernameValidator()(username)
        if email: EmailValidator()(email)
        validate_password(password,User(username=username,email=email))
    except ValidationError as e: return err(' '.join(e.messages))
    try:
        with transaction.atomic():
            user=User.objects.create_user(username=username,email=email,password=password)
            StudentProfile.objects.create(user=user,display_name=display,learning_level=level)
    except IntegrityError: return err('That username is already in use.',409)
    login(request,user)
    return JsonResponse({'ok':True,'user':user_data(user)},status=201)
@require_POST
def login_view(request):
    d=payload(request)
    if d is None: return err('Invalid request body.')
    user=authenticate(request,username=str(d.get('username','')).strip().lower(),password=d.get('password',''))
    if not user: return err('Username or password is incorrect.',401)
    login(request,user); return JsonResponse({'ok':True,'user':user_data(user)})
@require_POST
def logout_view(request): logout(request); return JsonResponse({'ok':True})
def user_data(user):
    p=getattr(user,'student_profile',None)
    return {'username':user.username,'display_name':p.display_name if p else user.username,'learning_level':p.learning_level if p else '', 'email':user.email}
@require_GET
@auth_required
def me(request):
    p=getattr(request.user,'student_profile',None)
    if not p: return err('Student profile is missing.',404)
    done=list(LessonProgress.objects.filter(user=request.user,completed=True).values_list('lesson_key',flat=True))
    best=AssessmentAttempt.objects.filter(user=request.user).order_by('-score').first()
    cert=Certificate.objects.filter(user=request.user,revoked=False).order_by('-issued_at').first()
    return JsonResponse({'ok':True,'user':user_data(request.user),'done':done,'best_score':best.score if best else None,'certificate':cert.certificate_id if cert else None})
@require_POST
@auth_required
def progress(request):
    d=payload(request)
    if d is None:return err('Invalid request body.')
    key=d.get('lesson_key'); completed=d.get('completed')
    if key not in LESSONS or not isinstance(completed,bool): return err('Invalid lesson update.')
    obj,_=LessonProgress.objects.get_or_create(user=request.user,lesson_key=key)
    obj.completed=completed; obj.save()
    count=LessonProgress.objects.filter(user=request.user,completed=True).count()
    return JsonResponse({'ok':True,'completed_count':count,'progress':round(count/len(LESSONS)*100)})
@require_POST
@auth_required
def assessment(request):
    d=payload(request)
    if d is None:return err('Invalid request body.')
    answers=d.get('answers')
    if not isinstance(answers,list) or len(answers)!=len(QUESTIONS): return err('Please answer all five questions.')
    if any(type(x) is not int or x not in (0,1,2) for x in answers): return err('Invalid answer selection.')
    score=sum(1 for i,a in enumerate(answers) if a==QUESTIONS[i]['c'])*20
    attempt=AssessmentAttempt.objects.create(user=request.user,score=score,passed=score>=80)
    return JsonResponse({'ok':True,'score':score,'passed':attempt.passed,'message':'Assessment passed.' if attempt.passed else 'Review the learning material and try again.'})
@require_POST
@auth_required
def issue_certificate(request):
    p=getattr(request.user,'student_profile',None)
    if not p:return err('Complete your learner profile first.',400)
    done=LessonProgress.objects.filter(user=request.user,completed=True).count()
    best=AssessmentAttempt.objects.filter(user=request.user,passed=True).order_by('-score').first()
    if done<len(LESSONS) or not best:return err('Complete all four learning modules and pass the assessment (80% or above) first.',403)
    cert=Certificate.objects.filter(user=request.user,revoked=False).first()
    if not cert: cert=Certificate.objects.create(user=request.user,display_name=p.display_name,learning_level=p.learning_level,score=best.score)
    return JsonResponse({'ok':True,'certificate':certificate_data(cert)})
def certificate_data(c): return {'certificate_id':c.certificate_id,'display_name':c.display_name,'learning_level':c.learning_level,'score':c.score,'issued_at':c.issued_at.isoformat(),'verification_url':f'/api/verify/{c.certificate_id}/'}
@require_GET
def verify_certificate(request,certificate_id):
    cert=Certificate.objects.filter(certificate_id=certificate_id.upper(),revoked=False).first()
    if not cert:return JsonResponse({'ok':True,'valid':False,'message':'No valid certificate record was found.'})
    return JsonResponse({'ok':True,'valid':True,'certificate':certificate_data(cert)})
