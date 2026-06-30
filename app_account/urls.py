from django.urls import path

from . import views


urlpatterns = [
    path('signup', views.SignUpView.as_view()),
    path('code-verify', views.VerifyCodeView.as_view()),
    path('new-code', views.GetNewCodeView.as_view()),
    path('change-info', views.ChangeInfoView.as_view()),
    
    path('token-refresh', views.TokenRefresh.as_view()),

    path('login', views.LoginView.as_view()),
    path('logout', views.LogoutView.as_view()),

]