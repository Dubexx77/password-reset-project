# Create your views here.

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.core.mail import send_mail
from .models import ResetToken

def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            # Create a simple, clean token string
            reset_obj = ResetToken.objects.create(user=user)
            
            # Send the email text cleanly
            # Change 'reset-password' to 'rp' here
            reset_link = f"http://127.0.0.1:8000/rp/{reset_obj.token}/"
            send_mail(
                'Password Reset Request',
                f'Click this clean link to reset your password: {reset_link}',
                'webmaster@localhost',
                [email],
                fail_silently=False,
            )
        except User.DoesNotExist:
            pass # Keep quiet for security reasons
        return redirect('/email-sent/')
        
    return render(request, 'authentication/forgot-password.html')

def email_sent_view(request):
    return render(request, 'authentication/email-sent.html')

def reset_password_view(request, token):
    # Fixes terminal/email soft-wrapping that injects rogue '=' signs
    token = token.replace('=', '')

    try:
        # Look up our custom token record
        token_record = ResetToken.objects.get(token=token)
    except ResetToken.DoesNotExist:
        return render(request, 'authentication/reset-password.html', {'validlink': False})

    # Strict Validation Check: Expiry and One-Time Use
    if not token_record.is_valid():
        return render(request, 'authentication/reset-password.html', {'validlink': False})

    errors = []
    if request.method == 'POST':
        p1 = request.POST.get('password1')
        p2 = request.POST.get('password2')

        # Custom Password Policy Validation Check
        if p1 != p2:
            errors.append("Passwords do not match.")
        elif len(p1) < 8:
            errors.append("Password must be at least 8 characters long.")
        elif p1.isdigit():
            errors.append("Password cannot be entirely numeric.")
        else:
            # Success! Update user password and burn the token
            user = token_record.user
            user.set_password(p1)
            user.save()
            
            token_record.is_used = True
            token_record.save()
            return redirect('/success/')

    return render(request, 'authentication/reset-password.html', {'validlink': True, 'errors': errors})

def success_view(request):
    return render(request, 'authentication/success.html')