from django.db import models


class Currency(models.TextChoices):
    UZS = "UZS", "So'm"
    USD = "USD", "Dollar"
    EUR = "EUR", "Euro"
    RUB = "RUB", "Rubl"


class Type(models.TextChoices):
    INCOME = "INCOME", "kirim"
    EXPENSE = "EXPENSE", "chiqim"