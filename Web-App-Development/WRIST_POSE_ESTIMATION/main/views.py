from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.http import Http404
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ProfileForm, SignUpForm
from .models import User, Subscription
from django.utils import timezone
from datetime import timedelta

def home(request):
    return render(request, 'main/home.html')

def login_page(request):
    if request.user.is_authenticated:
        raise Http404()
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'تم تسجيل الدخول بنجاح')
            return redirect('home')
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة')
            return render(request, 'main/login.html', {
                'username' : username,
            })
    
    return render(request, 'main/login.html')

def register(request):
    if request.user.is_authenticated:
        raise Http404()
    
    if request.method == 'POST':
        sign_up_form = SignUpForm(data = {
            'first_name' : request.POST.get('full_name'),
            'username' : request.POST.get('username'),
            'password1' : request.POST.get('password'),
            'password2' : request.POST.get('password_confirm'),
        })

        profile_form = ProfileForm(data = {
            'phone_number' : request.POST.get('phone'),
        }, files={
            'avatar' : request.FILES.get('profile_pic'),
        })

        if sign_up_form.is_valid() and profile_form.is_valid():
            user = sign_up_form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, 'تم تسجيل الحساب بنجاح')
            return redirect('login')
        else:
            sign_up_form_errors = sign_up_form.errors.as_text()
            profile_form_errors = profile_form.errors.as_text()
            if sign_up_form_errors:
                messages.error(request, sign_up_form_errors)
            elif profile_form_errors:
                messages.error(request, profile_form_errors)
            else:
                messages.error(request, 'حدث خطأ في تسجيل الحساب')
            return redirect('register')
    
    return render(request, 'main/register.html')

def logout_page(request):
    if request.user.is_anonymous:
        raise Http404()
    
    logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح')
    return redirect('home')

def pricing(request):
    is_premium = False
    if request.user.is_authenticated:
        try:
            is_premium = request.user.subscription.end_at > timezone.now()
        except:
            pass

    context = {
        'is_premium' : is_premium,
    }
    return render(request, 'main/pricing.html', context)

def profile(request, username):
    user = get_object_or_404(User, username=username)

    if request.method == 'POST' and request.user.is_superuser:
        action = request.POST.get('action')
        
        if action == 'activate':
            try:
                user.subscription.delete()
            except Subscription.DoesNotExist:
                pass

            Subscription.objects.create(user=user)
            messages.success(request, f'تم تفعيل اشتراك شهري لـ {user.username} بنجاح.')
            
        elif action == 'delete':
            try:
                user.subscription.delete()
                messages.success(request, 'تم حذف الاشتراك بنجاح')
            except Subscription.DoesNotExist:
                messages.error(request, 'لا يوجد اشتراك لحذفه')
                
        return redirect('profile', username=username)

    try:
        subscription = user.subscription
        status = 'active' if subscription.end_at > timezone.now() else 'expired'
    except Subscription.DoesNotExist:
        status = None

    context = {
        'user' : user,
        'status' : status,
    }

    return render(request, 'main/profile.html', context)

def wrist_pose_estimation(request):
    if request.user.is_anonymous:
        raise Http404()

    try:
        subscription = request.user.subscription
    except Subscription.DoesNotExist:
        return render(request, 'main/basic-wrist-pose-estimation.html')
    
    if request.user.subscription.end_at > timezone.now():
        return render(request, 'main/premium-wrist-pose-estimation.html')
    
    return render(request, 'main/basic-wrist-pose-estimation.html')