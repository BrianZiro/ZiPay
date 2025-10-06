from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path("", views.home, name="home"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/register/", views.register, name="register"),
    path("new-payment/", views.new_payment, name="new_payment"),
    path("reports/", views.reports, name="reports"),
    path("billing/", views.billing, name="billing"),
    path("profile/", views.profile, name="profile"),
    path('api/transactions/', views.transactions_api, name='transactions_api'),
    path('stk-push/', views.stk_push, name='stk_push'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('reports/', views.reports_view, name='reports'),
    path('api/reports/', views.reports_api, name='reports_api'),
    path('subscribe/', views.subscribe, name='subscribe'),
    path('subscription-success/', views.subscription_success, name='subscription_success'),
   
]
