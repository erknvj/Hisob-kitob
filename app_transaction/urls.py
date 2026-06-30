from django.urls import path

from . import views


urlpatterns = [
    path('create-list', views.TransactionsListCreateView.as_view()),
    path('delete-detail-update/<uuid:pk>', views.TransactionsDeleteDetailUpdateView.as_view()),

    path("transfer/list-create", views.TransferListCreate.as_view()),
    
    path("history/<str:time>", views.HistoryTransactionList.as_view()),
    
]

