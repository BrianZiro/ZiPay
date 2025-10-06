import requests
from django.conf import settings
from requests.auth import HTTPBasicAuth
import base64
from datetime import datetime

def get_access_token():
    auth = HTTPBasicAuth(settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET)
    r = requests.get(f"{settings.MPESA_BASE_URL}/oauth/v1/generate?grant_type=client_credentials", auth=auth)
    return r.json().get("access_token")

def lipa_na_mpesa(phone, amount):
    token = get_access_token()
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password = base64.b64encode(f"{settings.MPESA_EXPRESS_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}".encode()).decode()
    
    payload = {
        "BusinessShortCode": settings.MPESA_EXPRESS_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": str(phone),
        "PartyB": settings.MPESA_EXPRESS_SHORTCODE,
        "PhoneNumber": str(phone),
        "CallBackURL": settings.MPESA_CALLBACK_URL,
        "AccountReference": "ZiPay",
        "TransactionDesc": "Payment"
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    r = requests.post(f"{settings.MPESA_BASE_URL}/mpesa/stkpush/v1/processrequest", json=payload, headers=headers)
    return r.json()
