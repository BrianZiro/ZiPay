from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta



class Shopkeeper(AbstractUser):
    business_name = models.CharField(max_length=100, unique=True)
    till_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    paybill_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)


    USERNAME_FIELD = "username"  # default for now
    REQUIRED_FIELDS = ["business_name"]

    def __str__(self):
        return f"{self.business_name} ({self.till_number or self.paybill_number})"


class Transaction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, default="Unknown")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default="Pending")
    mpesa_transaction_id = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone} - {self.amount} - {self.status}"
    

class Subscription(models.Model):
    FREQUENCY_CHOICES = [
        ('Monthly', 'Monthly'),
        ('Weekly', 'Weekly')
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)  # Name of subscription (e.g., "Premium Plan")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    start_date = models.DateField()
    next_billing_date = models.DateField()
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.user.username} - {self.active}"


class UserSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=300)  # monthly subscription
    start_date = models.DateField(auto_now_add=True)
    next_payment_date = models.DateField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - KES {self.amount}"

    def update_next_payment(self):
        """Move next payment date to the next month"""
        self.next_payment_date += timedelta(days=30)  # approximate monthly increment
        self.save()