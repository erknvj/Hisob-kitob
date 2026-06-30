import re
import requests
from rest_framework.exceptions import ValidationError

from .constants import Currency


phone_regex = re.compile(r'^(\+998|998)?(90|91|93|94|95|97|99|88|98|33)\d{7}$')
email_regex = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')


def check_email_or_phone(data):
    if re.fullmatch(phone_regex, data):
        return 'phone'
    elif re.fullmatch(email_regex, data):
        return "email"
    else:
        raise ValidationError({
            'msg':"email yoki phone number xato kiritildi"
        })
    


def get_rate(currency_code):
    if currency_code.upper() == 'UZS':
        return 1.0 
        
    try:
        data = requests.get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/").json()
        for item in data:
            if item['Ccy'] == currency_code.upper():
                return float(item['Rate'])
        return None
    except:
        return None

def convert_currency(amount, from_currency, to_currency):
    rate_from = get_rate(from_currency)
    rate_to = get_rate(to_currency)

    if rate_from is None or rate_to is None:
        raise ValidationError({"msg": "Valyuta kursi topilmadi yoki valyuta turi noto'g'ri!"})
    
    amount_sum = float(amount) * rate_from
    result = amount_sum / rate_to
    return result



def get_currency(user_input):
    if user_input not in [Currency.UZS, Currency.USD, Currency.EUR, Currency.RUB]:
        raise ValidationError({
            "msg":"Bunday valyuta turi topilmadi!"
        })
    
    if str(user_input).upper() == Currency.USD:
        return Currency.USD
    elif str(user_input).upper() == Currency.EUR:
        return Currency.EUR
    elif str(user_input).upper() == Currency.RUB:
        return Currency.RUB
    else:
        return Currency.UZS