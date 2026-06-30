import re

from datetime import datetime
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.db.models import Q
from django.contrib.auth import authenticate

from .models import CustomUser, VIA_EMAIL, VIA_PHONE, NEW, CODE_VERIFY, DONE
from app_shared.utils import check_email_or_phone
from app_card.models import Cash




class SignUpSerializer(serializers.ModelSerializer):
    def __init__(self, *args, **kwargs):
        super(SignUpSerializer, self).__init__(*args, **kwargs)
        self.fields['email_or_phone_number'] = serializers.CharField(required=True, write_only=True)


    class Meta:
        model = CustomUser
        fields = ['id', 'auth_status', 'auth_type']
        read_only_fields = ['id', 'auth_status', 'auth_type']


    def create(self, validated_data):
        user = super().create(validated_data)
        if user.auth_type == VIA_EMAIL:
            code = user.generate_code(VIA_EMAIL)
            print(f"--------------------- EMAIL {code} -----------------------------")
        elif user.auth_type == VIA_PHONE:
            code = user.generate_code(VIA_PHONE)
            print(f"--------------------- PHONE NUMBER {code} -----------------------------")
        else:
            raise ValidationError({
            'msg':"email yoki phone number xato kiritildi"
        })
        user.save()
        return user
    


    def validate(self, data):
        data = self.auth_validate(data)
        return data


    def validate_email_or_phone_number(self, value):
        value = str(value).lower()
        user = CustomUser.objects.filter(Q(email=value) | Q(phone_number=value)).first()

        if user:
            self.check_active_code(user)
        if user and user.auth_status not in [NEW, CODE_VERIFY]:
            raise ValidationError({
            'msg':"Bunday email yoki tel. raqam royxatdan otilgan"
        })
        if user and user.auth_status in [NEW, CODE_VERIFY]:
            user.delete()

        return value
    

    def to_representation(self, instance):
        data =  super(SignUpSerializer, self).to_representation(instance)
        data.update(instance.token())
        return data

    
    @staticmethod
    def check_active_code(user):
        code = user.codes.filter(is_used=False, expire_time__gte = datetime.now()).first()
        if code:
            raise ValidationError({
                "msg":"Sizda aktiv kod bor"
            })
        return True



    @staticmethod
    def auth_validate(data):
        user_input = str(data.get('email_or_phone_number')).lower()
        user_auth_type = check_email_or_phone(user_input)

        if user_auth_type == 'email':
            data = {
                'email':user_input,
                'auth_type':VIA_EMAIL
            }
        elif user_auth_type == 'phone':
            data = {
                'phone_number':user_input,
                'auth_type':VIA_PHONE
            }
        else:
            raise ValidationError({
            'msg':"email yoki phone number xato kiritildi"
        })

        return data
    



class ChangeInfoSerializer(serializers.Serializer):
    first_name = serializers.CharField(required=True, write_only=True)
    username = serializers.CharField(required=True, write_only=True)
    email = serializers.EmailField(required=False, write_only=True)
    phone_number = serializers.CharField(required=False, write_only=True)
    password = serializers.CharField(required=True, write_only=True)
    conf_password = serializers.CharField(required=True, write_only=True)


    def validate_first_name(self, value):
        if not value.isalpha():
            raise ValidationError({
                "msg":"Ism faqat harflardan iborat bo'lishi kerak"
            })
        
        return value
    

    def validate_username(self, value):
        if not re.fullmatch(r"[A-Za-z0-9_]+", value):
            raise ValidationError({
                "msg":"Username harf, raqam va '_' belgidan iborat bo'lishi kerak"
            })

        username = CustomUser.objects.filter(username=value).first()
        if username:
            raise ValidationError({
                "msg":"Bunday username foydalanuvchi mavjud"
            })
        
        return value
    

    def validate(self, attrs):
        password = attrs.get('password')
        conf_password = attrs.get('conf_password')
        if len(password) < 8 or len(conf_password) < 8:
            raise ValidationError({
                "msg":"Parol uzunligi kamida 8 ta belgi bo'lishi kerak"
            })

        if password and conf_password and password != conf_password:
            raise ValidationError({
                "msg":"parollar mos emas"
            })

        return attrs
    

    def update(self, instance, validated_data):
        instance.first_name = str(validated_data.get('first_name')).capitalize()
        instance.username = str(validated_data.get('username')).lower()
        if validated_data.get('email'):
            instance.email = validated_data.get('email')
        if validated_data.get('phone_number'):
            instance.phone_number = validated_data.get('phone_number')
        instance.set_password(validated_data.get("password"))


        if instance.auth_status == NEW:
            raise ValidationError({
                "msg":"Siz hali to'liq ro'yxatdan o'tmagansiz"
            })
        
        instance.auth_status = DONE
        instance.save()

        Cash.objects.create(user=instance)


        return instance


    def to_representation(self, instance):
        return {
            "msg":"Ma'lumotlar yangilandi",
            "token":instance.token()
        } 
    


class LoginSerializer(serializers.Serializer):
    user_input = serializers.CharField(required=True, write_only=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        user_input = str(attrs.get('user_input')).lower()
        password = attrs.get('password')

        current_user = CustomUser.objects.filter(
            Q(username=user_input) |
            Q(email=user_input) |
            Q(phone_number=user_input)
        ).first()

        if not current_user:
            raise ValidationError({
                "msg":"Bunday usernameli foydalanuvchi yo'q"
            })
        
        if current_user.auth_status in [NEW, CODE_VERIFY]:
            raise ValidationError({
                "msg":"Siz hali to'liq ro'yxatdan o'tmagansiz"
            })
        
        user = authenticate(username=current_user.username, password=password)

        if not user:
            raise ValidationError({
                "msg":"Parol xato"
            })
        
        attrs['user'] = user
        return attrs