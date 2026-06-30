from django.db import models

from app_account.models import CustomUser
from app_shared.models import BaseModel
from app_shared.constants import Currency




class Card(BaseModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="cards")
    name = models.CharField(max_length=50)
    card_number = models.CharField(max_length=4)
    currency = models.CharField(max_length=3, choices=Currency.choices, default=Currency.UZS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)


    def __str__(self):
        return f"{self.user.username} - {self.name} - {self.card_number}"
    
    class Meta:
        unique_together = ("user", "card_number")



class Cash(BaseModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.user.username}"