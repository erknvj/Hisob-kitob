from datetime import datetime
from rest_framework.generics import CreateAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser, CODE_VERIFY, NEW, VIA_EMAIL, VIA_PHONE
from .serializer import SignUpSerializer, ChangeInfoSerializer, LoginSerializer


class SignUpView(CreateAPIView):
    serializer_class = SignUpSerializer
    queryset = CustomUser.objects.all()
    

class VerifyCodeView(APIView):
    def post(self, request):
        user = self.request.user
        code = self.request.data.get('code')

        self.check_code_verify(user, code)

        return Response({
            'id': user.id,
            'auth_status':user.auth_status,
            'msg':"code verified"
        })

    @staticmethod
    def check_code_verify(user, code):
        codes = user.codes.filter(is_used=False, code=code, expire_time__gte = datetime.now()).first()
        
        if codes is None:
            raise ValidationError({
                'msg':"Kod xato yoki yaroqsiz"
            })

        codes.is_used = True
        user.auth_status = CODE_VERIFY

        codes.save()
        user.save()

        return True


    
class GetNewCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        self.check_active_code(user)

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

        return Response({
            "msg":"Yangi kod yuborildi"
        })
    



    @staticmethod
    def check_active_code(user):
        code = user.codes.filter(is_used=False, expire_time__gte = datetime.now()).first()

        if code:
            raise ValidationError({
                "msg":"Sizda aktiv kod bor"
            })
        
        if user.auth_status != NEW:
            raise ValidationError({
                "msg":"Sizga yangi kod berilmaydi"
            })

        return True
        


class ChangeInfoView(UpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ChangeInfoSerializer
    queryset = CustomUser.objects.all()

    def get_object(self):
        return self.request.user


class TokenRefresh(APIView):
    def get(self, request):
        refresh = self.request.data.get("refresh")
        token = RefreshToken(refresh)

        return Response({
            "refresh":str(token),
            "access":str(token.access_token)

        })
    
    

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data.get('user')

        return Response({
            "msg":"Login qilindi",
            "tokens":user.token()
        })



class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({
                "msg":"Logout qilindi"
            })
        
        except Exception as e:
            return Response({
                "error":str(e)
            })