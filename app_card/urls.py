from django.urls import path

from . import views


urlpatterns = [
    path('create-list', views.CardCreateListView.as_view()),
    path('detail-delete-update/<uuid:pk>', views.CardDetailDeleteUpdate.as_view()),

    path('cash', views.CashListView.as_view()),
]