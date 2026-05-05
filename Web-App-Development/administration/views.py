from django.shortcuts import render, Http404
from main.models import Subscription
from django.contrib.auth.models import User
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.db.models import Q

def administration(request):
    if not request.user.is_superuser:
        raise Http404()

    offset = int(request.GET.get('offset', 0))
    limit = 10
    query = request.GET.get('q', '').strip()
    
    users = User.objects.all().order_by('-date_joined')
    if query:
        users = users.filter(Q(username__icontains=query) | Q(first_name__icontains=query))
        
    total_users = users.count()
    users_slice = users[offset:offset+limit]
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1':
        users_data = []
        for user in users_slice:
            avatar_url = None
            try:
                if user.profile and user.profile.avatar:
                    avatar_url = user.profile.avatar.url
            except Exception:
                pass
                
            users_data.append({
                'username': user.username,
                'first_name': user.first_name or user.username,
                'avatar_url': avatar_url
            })
        return JsonResponse({
            'users': users_data,
            'has_next': offset + limit < total_users,
            'next_offset': offset + limit,
            'total_users': total_users
        })
    
    next_offset = offset + limit if offset + limit < total_users else None

    context = {
        'users': users_slice,
        'next_offset': next_offset,
        'total_users': total_users,
        'query': query,
    }
    return render(request, 'administration/administration.html', context)