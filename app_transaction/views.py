from django.shortcuts import render
from datetime import datetime, timedelta
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Transaction, Transfer
from .serializer import TransactionSerializer, TransactionUpdateSerializer, TransferSerializer, HistoryTransactionSerializer
from app_shared.permissions import IsOwner

class TransactionsListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer

    def get_serializer_context(self):
        return {'request': self.request}

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)
    



class TransactionsDeleteDetailUpdateView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsOwner]
    queryset = Transaction.objects.all()
    serializer_class = TransactionUpdateSerializer

    def get_serializer_context(self):
        return {'request': self.request}

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)
    


class TransferListCreate(ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    queryset = Transfer.objects.all()
    serializer_class = TransferSerializer

    def get_serializer_context(self):
        return {'request': self.request}

    def get_queryset(self):
        return Transfer.objects.filter(user=self.request.user)
    


class HistoryTransactionList(APIView):
    def get(self, request, time):
        now = datetime.now()

        if time == "month":
            start_date = now - timedelta(weeks=30)
        elif time == "week":
            start_date = now - timedelta(weeks=7)
        elif time == "day":
            start_date = now - timedelta(weeks=1)
        else:
            raise ValidationError({
                "msg":"Xato!"
            })
        
        transactions = Transaction.objects.filter(user=request.user, created_at__gte=start_date).order_by('-created_at')

        serializer = HistoryTransactionSerializer(transactions, many=True)

        return Response(serializer.data)