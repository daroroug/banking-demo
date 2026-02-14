from django.utils import timezone
from dateutil.relativedelta import relativedelta
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from transactions.constants import DEPOSIT, WITHDRAWAL
from transactions.models import Transaction

from .serializers import (
    AccountSerializer,
    TransactionSerializer,
    DepositSerializer,
    WithdrawSerializer,
)


class AccountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        account = request.user.account
        serializer = AccountSerializer(account)
        return Response(serializer.data)


class TransactionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        transactions = Transaction.objects.filter(
            account=request.user.account
        ).order_by('-timestamp')[:50]
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data)


class DepositView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        account = request.user.account
        serializer = DepositSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data['amount']

        if not account.initial_deposit_date:
            now = timezone.now()
            next_interest_month = int(
                12 / account.account_type.interest_calculation_per_year
            )
            account.initial_deposit_date = now
            account.interest_start_date = now + relativedelta(months=+next_interest_month)

        account.balance += amount
        account.save(update_fields=['initial_deposit_date', 'balance', 'interest_start_date'])

        Transaction.objects.create(
            account=account,
            amount=amount,
            balance_after_transaction=account.balance,
            transaction_type=DEPOSIT,
        )

        return Response({
            'status': 'success',
            'message': f'KES {amount} deposited successfully',
            'balance': str(account.balance),
        })


class WithdrawView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        account = request.user.account
        serializer = WithdrawSerializer(
            data=request.data, context={'account': account}
        )
        serializer.is_valid(raise_exception=True)

        amount = serializer.validated_data['amount']
        account.balance -= amount
        account.save(update_fields=['balance'])

        Transaction.objects.create(
            account=account,
            amount=amount,
            balance_after_transaction=account.balance,
            transaction_type=WITHDRAWAL,
        )

        return Response({
            'status': 'success',
            'message': f'KES {amount} withdrawn successfully',
            'balance': str(account.balance),
        })
