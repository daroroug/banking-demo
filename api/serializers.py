from decimal import Decimal

from django.conf import settings
from rest_framework import serializers

from accounts.models import UserBankAccount, BankAccountType
from transactions.models import Transaction


class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankAccountType
        fields = ['name', 'annual_interest_rate', 'maximum_withdrawal_amount']


class AccountSerializer(serializers.ModelSerializer):
    account_type = AccountTypeSerializer(read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = UserBankAccount
        fields = ['account_no', 'email', 'name', 'account_type', 'balance',
                  'initial_deposit_date', 'interest_start_date']

    def get_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"


class TransactionSerializer(serializers.ModelSerializer):
    transaction_type_display = serializers.CharField(
        source='get_transaction_type_display', read_only=True
    )

    class Meta:
        model = Transaction
        fields = ['id', 'amount', 'balance_after_transaction',
                  'transaction_type', 'transaction_type_display', 'timestamp']


class DepositSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)

    def validate_amount(self, value):
        if value < settings.MINIMUM_DEPOSIT_AMOUNT:
            raise serializers.ValidationError(
                f"Minimum deposit is KES {settings.MINIMUM_DEPOSIT_AMOUNT}"
            )
        return value


class WithdrawSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)

    def validate_amount(self, value):
        account = self.context['account']
        if value < settings.MINIMUM_WITHDRAWAL_AMOUNT:
            raise serializers.ValidationError(
                f"Minimum withdrawal is KES {settings.MINIMUM_WITHDRAWAL_AMOUNT}"
            )
        if value > account.account_type.maximum_withdrawal_amount:
            raise serializers.ValidationError(
                f"Maximum withdrawal is KES {account.account_type.maximum_withdrawal_amount}"
            )
        if value > account.balance:
            raise serializers.ValidationError(
                f"Insufficient funds. Balance: KES {account.balance}"
            )
        return value
