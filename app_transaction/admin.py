from django.contrib import admin

from .models import Transaction,Transfer

admin.site.register(Transaction)
admin.site.register(Transfer)

