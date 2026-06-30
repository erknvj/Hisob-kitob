from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from decimal import Decimal

from .models import Transaction, Transfer
from app_shared.constants import Type
from app_card.models import Cash, Card
from app_category.models import Category
from app_shared.utils import convert_currency


class TransactionSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field='name', queryset=Category.objects.none())
    card_number = serializers.SlugRelatedField(required=False, slug_field='card_number', queryset=Card.objects.none())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context['request'].user
        self.fields['category'].queryset = Category.objects.filter(user=user)
        self.fields['card_number'].queryset = Card.objects.filter(user=user)

    type = serializers.CharField()

    class Meta:
        model = Transaction
        fields = ['id','user', 'card_number', 'amount', 'type', 'category', 'comment']
        read_only_fields = ['user', 'card_number']

    
    def validate(self, attrs):
        user = self.context['request'].user
        amount = attrs.get('amount')
        trans_type = attrs.get('type')
        card = attrs.get('card_number')


        if card:
            if card.user != user:
                raise ValidationError({"msg": "Bu karta sizga tegishli emas!"})
            
    

        if str(trans_type).lower() in ['kirim', 'chiqim']:
            if str(trans_type).lower() == 'kirim':
                trans_type = Type.INCOME
            else:
                trans_type = Type.EXPENSE
        else:
            raise ValidationError({
                "msg":"'kirim' yoki 'chiqim' bo'lishi kerak!"
            })
        
        attrs['type'] = trans_type

        

        if trans_type == Type.EXPENSE:
            if card:
                if card.amount < amount:
                    raise ValidationError({
                        "msg":"Kartada mablag yetarli emas"
                    })
            else:
                cash = Cash.objects.filter(user=user).first()
                if cash.amount < amount:
                    raise ValidationError({
                        "msg":"Naqt pulda mablag yetarli emas"
                    })

        return attrs
    

    def create(self, validated_data):
        user = self.context['request'].user
        amount = validated_data.get('amount')
        trans_type = validated_data.get('type')
        card = validated_data.get('card_number')

        if card:
            if trans_type == Type.INCOME:
                card.amount += amount
            else:
                card.amount -= amount
            
            card.save()
        else:
            cash, created = Cash.objects.get_or_create(user=user)
            if trans_type == Type.INCOME:
                cash.amount += amount
            else:
                cash.amount -= amount
            cash.save()
                
        return Transaction.objects.create(user=user, **validated_data)





class TransactionUpdateSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field='name', queryset=Category.objects.none())
    card_number = serializers.SlugRelatedField(required=False, slug_field='card_number', queryset=Card.objects.none())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context['request'].user
        self.fields['category'].queryset = Category.objects.filter(user=user)
        self.fields['card_number'].queryset = Card.objects.filter(user=user)


    class Meta:
        model = Transaction
        fields = '__all__'


    def update(self, instance, validated_data):
        instance.card_number = validated_data.get("card_number", instance.card_number)
        instance.amount = validated_data.get("amount", instance.amount)
        instance.type = validated_data.get("type", instance.type)
        instance.category = validated_data.get("category", instance.category)
        instance.comment = validated_data.get("comment", instance.comment)

        instance.save()
        return instance
    



class TransferSerializer(serializers.ModelSerializer):
    from_card = serializers.SlugRelatedField(required=False, slug_field='card_number', queryset=Card.objects.all())
    to_card = serializers.SlugRelatedField(required=False, slug_field='card_number', queryset=Card.objects.all())


    class Meta:
        model = Transfer
        fields = ['id','user', "from_card", "to_card", "amount", 'result']
        read_only_fields = ['user', 'result']

    

    def validate(self, attrs):
        user = self.context['request'].user
        from_card = attrs.get("from_card")
        to_card = attrs.get("to_card")
        amount = attrs.get("amount")


        if from_card.user != user or to_card.user != user:
            raise ValidationError({
                "msg":"Bu karta sizga tegishli emas"
            })
        
        if from_card == to_card:
            raise ValidationError({
                "msg":"Kiritilgan karta bir xil"
            })

        if from_card.amount < amount:
            raise ValidationError({
                "msg":"Kartada mablag yetarli emas"
            })
        
        return attrs
    

    def create(self, validated_data):
        user = self.context['request'].user
        from_card = validated_data.get("from_card")
        to_card = validated_data.get("to_card")
        amount = validated_data.get("amount")
        


        if from_card.currency == to_card.currency:
            from_card.amount -= amount
            to_card.amount += amount
            result=amount
        
        else:
            result = convert_currency(amount, from_card.currency, to_card.currency)
            from_card.amount -= amount
            to_card.amount += Decimal(str(result))

        from_card.save()
        to_card.save()

        return Transfer.objects.create(
            user=user,
            from_card=from_card,
            to_card=to_card,
            amount=amount,
            result=result
        )



class HistoryTransactionSerializer(serializers.ModelSerializer):
    card_number = serializers.CharField(source='card_number.card_number', read_only=True)
    category = serializers.CharField(source='category.name', read_only=True)
    class Meta:
        model = Transaction
        fields = '__all__'


















