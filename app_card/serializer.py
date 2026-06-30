from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import Card, Cash
from app_shared.constants import Currency
from app_shared.utils import get_currency


class CardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Card
        fields = ["id", "user", "name", "card_number", "amount", "currency"]
        read_only_fields = ['user']

    
    def validate(self, attrs):
        card_number = attrs.get("card_number")
        amount = attrs.get("amount")
        temp_currency = attrs.get("currency")

        if card_number:
            if len(card_number) != 4:
                raise ValidationError({
                    "msg":"oxirgi 4 ta karta raqami bo'lishi kerak"
                })
            

        if amount:
            if amount < 0:
                raise ValidationError({
                    "msg":"Balans 0 dan kichik bolmasligi kerak"
                })
            
        if temp_currency:
            currency = get_currency(temp_currency)
            attrs['currency'] = currency
            
            
        return attrs
        


class CashSerializer(serializers.ModelSerializer):
    class Meta:
        model=Cash
        fields='__all__'

   