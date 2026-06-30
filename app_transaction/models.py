from django.db import models


from app_shared.models import BaseModel
from app_account.models import CustomUser
from app_shared.constants import Type
from app_card.models import Card
from app_category.models import Category


class Transaction(BaseModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="transactions")
    card_number = models.ForeignKey(Card, on_delete=models.CASCADE, null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=8, choices=Type.choices)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    comment = models.TextField(null=True, blank=True)
    

    def __str__(self):
        cash_or_card = self.card_number.card_number if self.card_number else 'cash'
        return f"{self.user.username} - {cash_or_card} - {self.type} - {self.amount}"
    



class Transfer(BaseModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    from_card = models.ForeignKey(Card, on_delete=models.CASCADE, null=True, blank=True , related_name="from_card_transfer")
    to_card = models.ForeignKey(Card, on_delete=models.CASCADE, null=True, blank=True, related_name="to_card_transfer")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    result = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)


    def __str__(self):
        from_card_or_cash = self.from_card.card_number if self.from_card else 'cash'
        to_card_or_cash = self.to_card.card_number if self.to_card else 'cash'

        return f"{self.user.username} - {from_card_or_cash} -> {to_card_or_cash} - {self.amount} - {self.result}" 