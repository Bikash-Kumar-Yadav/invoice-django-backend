from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from .serializers import RegisterSerializer
from .models import OTP
import random
from django.core.mail import send_mail
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken

# -----------------------
# Register User
# -----------------------
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        # Generate OTP
        otp_code = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, code=otp_code)
        # Send OTP email
        send_mail(
            subject='Your OTP Code',
            message=f'Your OTP is {otp_code}',
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return Response(
            {"message": "User registered successfully. OTP sent to email."},
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# -----------------------
# Verify OTP
# -----------------------
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    username = request.data.get('username')
    otp_code = request.data.get('otp')
    if not username or not otp_code:
        return Response({"error": "Username and OTP required"}, status=400)

    try:
        user = User.objects.get(username=username)
        otp = OTP.objects.filter(user=user, code=otp_code, is_verified=False).last()
        if otp is None:
            return Response({"error": "Invalid OTP"}, status=400)
        if otp.is_expired():
            return Response({"error": "OTP expired"}, status=400)

        otp.is_verified = True
        otp.save()
        return Response({"message": "OTP verified successfully"}, status=200)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)


# -----------------------
# Login (only if OTP verified)
# -----------------------
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    if not username or not password:
        return Response({"error": "Username and password required"}, status=400)

    try:
        user = User.objects.get(username=username)
        # Check if OTP is verified
        otp_verified = OTP.objects.filter(user=user, is_verified=True).exists()
        if not otp_verified:
            return Response({"error": "OTP not verified"}, status=400)

        if not user.check_password(password):
            return Response({"error": "Invalid credentials"}, status=400)

        # Generate JWT
        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        })
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)
    
@api_view(['POST'])
@permission_classes([IsAuthenticated])   
def logout_view(request):
  return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)


# -----------------------
# Profile
# -----------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    user = request.user
    return Response({
        "id": user.id,
        "username": user.username,
        "email": user.email
    })
    

