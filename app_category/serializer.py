from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import Category
from app_shared.constants import Type


class CategorySerializer(serializers.ModelSerializer):
    type = serializers.CharField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'type']


    def validate_type(self, value):
        if value.lower() not in ['kirim', 'chiqim']:
            raise ValidationError("Faqat 'kirim' yoki 'chiqim'")
        return value


    def create(self, validated_data):
        value = validated_data.pop("type").lower()

        if value == "chiqim":
            validated_data["type"] = Type.EXPENSE
        else:
            validated_data["type"] = Type.INCOME

        return Category.objects.create(**validated_data)



class CategoryUpdateSerializer(serializers.Serializer):
    name = serializers.CharField()
    type = serializers.CharField()

    def validate_type(self, value):
        if value.lower() not in ['kirim', 'chiqim']:
            raise ValidationError("Faqat 'kirim' yoki 'chiqim'")
        return value
    
    
    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        if validated_data.get('type'):
            if str(validated_data.get('type')).lower() == 'chiqim':
                instance.type = Type.EXPENSE
            else:
                instance.type = Type.INCOME
        
        instance.save()

        return instance


    def to_representation(self, instance):
        return {
            "msg":"Ma'lumotlar yangilandi"
        } 
    



class CategoryDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'type']