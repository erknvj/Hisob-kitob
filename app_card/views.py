from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Card, Cash
from app_account.models import CustomUser
from .serializer import CardSerializer, CashSerializer
from app_shared.permissions import IsOwner


class CardCreateListView(ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    queryset = Card.objects.all()
    serializer_class = CardSerializer


    def get_queryset(self):
        cards = Card.objects.filter(user=self.request.user)
        return cards
    

    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



class CardDetailDeleteUpdate(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsOwner]
    queryset = Card.objects.all()
    serializer_class = CardSerializer

    
class CashListView(ListAPIView):
    permission_classes = [IsOwner]
    queryset = Cash.objects.all()
    serializer_class = CashSerializer

    def get_queryset(self):
        return Cash.objects.filter(user=self.request.user)

