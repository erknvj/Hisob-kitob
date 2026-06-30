from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView, UpdateAPIView, RetrieveDestroyAPIView
from rest_framework.permissions import IsAuthenticated

from .models import Category
from app_account.models import CustomUser
from .serializer import CategorySerializer, CategoryUpdateSerializer, CategoryDetailSerializer
from app_shared.permissions import IsOwner



class CategoryCreateView(ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    


class CategoryUpdateView(UpdateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategoryUpdateSerializer
    permission_classes = [IsOwner]



class CategoryDetailDeleteView(RetrieveDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategoryDetailSerializer
    permission_classes = [IsOwner]

