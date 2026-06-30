from django.urls import path

from . import views


urlpatterns = [
    path('create-list', views.CategoryCreateView.as_view()),
    path('update/<uuid:pk>', views.CategoryUpdateView.as_view()),
    path('detail-delete/<uuid:pk>', views.CategoryDetailDeleteView.as_view()),
]