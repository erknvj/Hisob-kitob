import random

from django.db import models
from django.contrib.auth.models import AbstractUser
from app_shared.models import BaseModel
from datetime import datetime, timedelta
from config.settings import EMAIL_EXPIRATION_TIME, PHONE_EXPIRATION_TIME
from rest_framework_simplejwt.tokens import RefreshToken


NEW, CODE_VERIFY, DONE  = ("new", 'code_verify', 'done')
VIA_EMAIL, VIA_PHONE = ('via_email', 'via_phone')


class CustomUser(AbstractUser, BaseModel):
    AUTH_STATUS = (
        (NEW, NEW),
        (CODE_VERIFY, CODE_VERIFY),
        (DONE, DONE)
    )

    AUTH_TYPE = (
        (VIA_EMAIL, VIA_EMAIL),
        (VIA_PHONE, VIA_PHONE),
    )

    auth_status = models.CharField(max_length=11, choices=AUTH_STATUS, default=NEW)
    auth_type = models.CharField(max_length=9, choices=AUTH_TYPE)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone_number = models.CharField(max_length=13, unique=True, null=True, blank=True)

    
    def __str__(self):
        return self.username
    
    
    def generate_code(self, verify_type):
        code = random.randint(1000, 9999)
        CodeVerify.objects.create(
            user=self,
            code=code,
            verify_type=verify_type
        )

        return code


    def token(self):
        refresh = RefreshToken.for_user(self)

        return {
            'access': str(refresh.access_token),
            "refresh": str(refresh)
        }


    def username_check(self):
        if not self.username:
            temp_username = str(self.id).split('-')[-1]
            while CustomUser.objects.filter(username=temp_username).exists():
                temp_username += str(random.randint(1,9))

            self.username = temp_username

    
    def pass_check(self):
        if not self.password:
            temp_pass = str(self.id).split('-')[-1]


    def pass_hashing(self):
        if not self.password.startswith('pbkdf2_sha256'):
            self.set_password(self.password)


    def email_check(self):
        if self.email:
            temp_email = self.email.lower()
            self.email = temp_email


    def clean(self):
        self.username_check()
        self.pass_check()
        self.pass_hashing()
        self.email_check()

    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)





class CodeVerify(models.Model):
    VERIFY_TYPE = (
        (VIA_EMAIL, VIA_EMAIL),
        (VIA_PHONE, VIA_PHONE),
    )

    user = models.ForeignKey(to=CustomUser, on_delete=models.CASCADE, related_name='codes')
    expire_time = models.DateTimeField()
    code = models.CharField(max_length=6)
    is_used = models.BooleanField(default=False)
    verify_type = models.CharField(max_length=9, choices=VERIFY_TYPE)

    def __str__(self):
        return f"user: {self.user.username} | code: {self.code}"
    
    
    def save(self, *args, **kwargs):
        if self.verify_type == VIA_EMAIL:
            self.expire_time = datetime.now() + timedelta(minutes=PHONE_EXPIRATION_TIME)
        
        else:
            self.expire_time = datetime.now() + timedelta(minutes=EMAIL_EXPIRATION_TIME)

        super().save(*args, **kwargs)











        
