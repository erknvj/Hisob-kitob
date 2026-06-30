from django.db import models

from app_shared.models import BaseModel
from app_shared.constants import Type
from app_account.models import CustomUser




class Category(BaseModel):
    

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=120)
    type = models.CharField(max_length=7, choices=Type.choices)


    def __str__(self):
        return f"{self.user.username} - {self.name} - {self.type}"
    
