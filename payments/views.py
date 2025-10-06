from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import ShopkeeperCreationForm
from django.http import JsonResponse
from .models import Transaction
import json
from django.views.decorators.csrf import csrf_exempt
from .mpesa import lipa_na_mpesa
from .forms import EditProfileForm
from django.db.models import Sum, Count
from datetime import datetime, timedelta
import time
from .models import Subscription
from django.utils import timezone
from .models import UserSubscription



def register(request):
    if request.method == "POST":
        form = ShopkeeperCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)   # auto login
            return redirect("home")   # make sure 'home' is in urls.py
        else:
            print(form.errors)  # debug errors in console
    else:
        form = ShopkeeperCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def home(request):
    return render(request, "registration/home.html")

@login_required
def new_payment(request):
    return render(request, "registration/new_payment.html")

@login_required
def reports(request):
    return render(request, "registration/reports.html")

@login_required
def billing(request):
    return render(request, "registration/billing.html")

@login_required
def profile(request):
    return render(request, "registration/profile.html")


@login_required
def transactions_api(request):
    """
    Return the last 50 transactions for the logged-in user
    """
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')[:50]

    data = []
    for t in transactions:
        data.append({
            "phone": t.phone,
            "amount": float(t.amount),
            "status": t.status,
            "time": t.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return JsonResponse({"transactions": data})

@csrf_exempt
@login_required
def stk_push(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "message": "Only POST allowed"})

    try:
        data = json.loads(request.body)
        phone = data.get("phone")
        amount = data.get("amount")

        if not phone or not amount:
            return JsonResponse({"success": False, "message": "Phone and amount required"})

        response = lipa_na_mpesa(phone, amount)
        checkout_id = response.get("CheckoutRequestID")

        transaction = Transaction.objects.create(
            user=request.user,
            phone=phone,
            amount=amount,
            status="Pending",
            mpesa_transaction_id=checkout_id
        )

        return JsonResponse({
            "success": True,
            "status": "Pending", #starts as pending
            "transaction_id": checkout_id
        })

    except Exception as e:
        print(e)
        return JsonResponse({"success": False, "message": str(e)})



@csrf_exempt
def mpesa_callback(request):
    data = json.loads(request.body)
    result = data.get("Body", {}).get("stkCallback", {})
    checkout_id = result.get("CheckoutRequestID")
    result_code = result.get("ResultCode")

    try:
        transaction = Transaction.objects.get(mpesa_transaction_id=checkout_id)
        if result_code == 0:
            transaction.status = "Paid"
        else:
            transaction.status = "Failed"
        transaction.save()
    except Transaction.DoesNotExist:
        pass

    return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})


@login_required
def edit_profile(request):
    user = request.user

    if request.method == "POST":
        form = EditProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EditProfileForm(instance=user)

    return render(request, 'edit_profile.html', {'form': form})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import EditProfileForm
from .models import Shopkeeper  # Your custom user model

# --------------------------
# Profile Page View
# --------------------------
@login_required
def profile_view(request):
    """
    Display the logged-in user's profile information.
    """
    user = request.user
    return render(request, 'profile.html', {'user': user})


# --------------------------
# Edit Profile View
# --------------------------
@login_required
def edit_profile(request):
    """
    Allow the logged-in user to edit their profile information.
    """
    user = request.user

    if request.method == 'POST':
        form = EditProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = EditProfileForm(instance=user)

    return render(request, 'registration/edit_profile.html', {'form': form})

@login_required
def reports_view(request):
    user = request.user

    # Today's date
    today = datetime.today()
    month = today.month
    year = today.year

    # Daily transactions
    daily_transactions = Transaction.objects.filter(
        user=user,
        created_at__date=today
    )
    daily_total = daily_transactions.aggregate(total=Sum('amount'))['total'] or 0
    daily_count = daily_transactions.count()

    # Monthly transactions
    monthly_transactions = Transaction.objects.filter(
        user=user,
        created_at__year=year,
        created_at__month=month
    )
    monthly_total = monthly_transactions.aggregate(total=Sum('amount'))['total'] or 0
    monthly_count = monthly_transactions.count()

    # Overall totals
    total_transactions = Transaction.objects.filter(user=user)
    total_revenue = total_transactions.aggregate(total=Sum('amount'))['total'] or 0
    total_count = total_transactions.count()

    # Prepare data for last 7 days chart
    last_7_days = []
    amounts_last_7_days = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        transactions_day = Transaction.objects.filter(user=user, created_at__date=day)
        last_7_days.append(day.strftime("%d %b"))
        amounts_last_7_days.append(transactions_day.aggregate(total=Sum('amount'))['total'] or 0)

    context = {
        'daily_total': daily_total,
        'daily_count': daily_count,
        'monthly_total': monthly_total,
        'monthly_count': monthly_count,
        'total_revenue': total_revenue,
        'total_count': total_count,
        'chart_labels': last_7_days,
        'chart_data': amounts_last_7_days,
    }

    return render(request, 'registration/reports.html', context)



@login_required
def reports_api(request):
    user = request.user
    today = datetime.today()
    month = today.month
    year = today.year

    # Daily
    daily_transactions = Transaction.objects.filter(user=user, created_at__date=today)
    daily_total = daily_transactions.aggregate(total=Sum('amount'))['total'] or 0
    daily_count = daily_transactions.count()

    # Monthly
    monthly_transactions = Transaction.objects.filter(user=user, created_at__year=year, created_at__month=month)
    monthly_total = monthly_transactions.aggregate(total=Sum('amount'))['total'] or 0
    monthly_count = monthly_transactions.count()

    # Overall
    total_transactions = Transaction.objects.filter(user=user)
    total_revenue = total_transactions.aggregate(total=Sum('amount'))['total'] or 0
    total_count = total_transactions.count()

    # Last 7 days for chart
    last_7_days = []
    amounts_last_7_days = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        transactions_day = Transaction.objects.filter(user=user, created_at__date=day)
        last_7_days.append(day.strftime("%d %b"))
        amounts_last_7_days.append(transactions_day.aggregate(total=Sum('amount'))['total'] or 0)

    return JsonResponse({
        'daily_total': daily_total,
        'daily_count': daily_count,
        'monthly_total': monthly_total,
        'monthly_count': monthly_count,
        'total_revenue': total_revenue,
        'total_count': total_count,
        'chart_labels': last_7_days,
        'chart_data': amounts_last_7_days,
    })

# List all subscriptions
def subscriptions_view(request):
    subs = Subscription.objects.filter(user=request.user).order_by('-start_date')
    return render(request, 'registration/subscriptions.html', {'subscriptions': subs})

# Create a new subscription
def create_subscription(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        amount = request.POST.get('amount')
        frequency = request.POST.get('frequency')
        start_date = request.POST.get('start_date')
        # Set next billing date same as start date initially
        Subscription.objects.create(
            user=request.user,
            name=name,
            amount=amount,
            frequency=frequency,
            start_date=start_date,
            next_billing_date=start_date
        )
        return redirect('subscriptions')
    return render(request, 'registration/create_subscription.html')

@login_required
def subscribe(request):
    user = request.user

    if request.method == "POST":
        # Fixed monthly subscription amount
        amount = 300  

        subscription, created = UserSubscription.objects.get_or_create(
            user=user,
            defaults={'amount': amount, 'next_payment_date': timezone.now().date()}
        )

        if not created:
            # Reactivate if already exists
            subscription.active = True
            subscription.save()

        # TODO: Integrate M-Pesa payment here
        return redirect('subscription_success')

    return render(request, 'registration/subscribe.html', {'amount': 300})

@login_required
def subscription_success(request):
    return render(request, 'registration/subscription_success.html')
