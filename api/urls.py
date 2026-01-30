from django.urls import path
from .views import AccountView, TransactionListView, DepositView, WithdrawView

urlpatterns = [
    path('account/', AccountView.as_view(), name='api_account'),
    path('transactions/', TransactionListView.as_view(), name='api_transactions'),
    path('deposit/', DepositView.as_view(), name='api_deposit'),
    path('withdraw/', WithdrawView.as_view(), name='api_withdraw'),
]
