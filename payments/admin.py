from django.contrib import admin
from .models import Shopkeeper, Transaction
from .models import UserSubscription


# Register your models here.

@admin.register(Shopkeeper)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "business_name", "till_number", "paybill_number", "email", "date_joined")
    search_fields = ("username", "business_name", "till_number", "paybill_number", "email")



@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "amount", "status", "time_display")
    list_filter = ("status", "created_at")  # Only use actual model fields
    search_fields = ("phone", "user__username")


    def time_display(self, obj):
        return obj.created_at.strftime("%H:%M:%S")  # Only time portion
    time_display.short_description = 'Time'

@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'active', 'start_date', 'next_payment_date')
    list_filter = ('active', 'start_date', 'next_payment_date')
    search_fields = ('user__username',)