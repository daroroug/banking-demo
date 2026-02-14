"""
Seed the banking system with demo data.
Idempotent — skips if admin user already exists.
"""

from decimal import Decimal
from datetime import date

from django.core.management.base import BaseCommand
from django.conf import settings

from accounts.models import User, BankAccountType, UserBankAccount, UserAddress


DEMO_USERS = [
    {"email": "alice@demo.com", "first_name": "Alice", "last_name": "Mwangi", "gender": "F", "balance": Decimal("50000.00")},
    {"email": "bob@demo.com", "first_name": "Bob", "last_name": "Ochieng", "gender": "M", "balance": Decimal("125000.00")},
    {"email": "carol@demo.com", "first_name": "Carol", "last_name": "Wanjiku", "gender": "F", "balance": Decimal("75000.00")},
    {"email": "david@demo.com", "first_name": "David", "last_name": "Kamau", "gender": "M", "balance": Decimal("200000.00")},
    {"email": "eve@demo.com", "first_name": "Eve", "last_name": "Njeri", "gender": "F", "balance": Decimal("30000.00")},
    {"email": "frank@demo.com", "first_name": "Frank", "last_name": "Otieno", "gender": "M", "balance": Decimal("90000.00")},
    {"email": "grace@demo.com", "first_name": "Grace", "last_name": "Akinyi", "gender": "F", "balance": Decimal("150000.00")},
    {"email": "henry@demo.com", "first_name": "Henry", "last_name": "Kiprop", "gender": "M", "balance": Decimal("45000.00")},
    {"email": "irene@demo.com", "first_name": "Irene", "last_name": "Chebet", "gender": "F", "balance": Decimal("60000.00")},
    {"email": "james@demo.com", "first_name": "James", "last_name": "Mutua", "gender": "M", "balance": Decimal("110000.00")},
]

PASSWORD = "demo1234"


class Command(BaseCommand):
    help = "Seed the database with demo banking data"

    def handle(self, *args, **options):
        if User.objects.filter(email="admin@bank.com").exists():
            self.stdout.write(self.style.WARNING("Seed data already exists. Skipping."))
            return

        # Account types
        savings = BankAccountType.objects.create(
            name="Savings",
            maximum_withdrawal_amount=Decimal("500000.00"),
            annual_interest_rate=Decimal("3.50"),
            interest_calculation_per_year=12,
        )
        current = BankAccountType.objects.create(
            name="Current",
            maximum_withdrawal_amount=Decimal("1000000.00"),
            annual_interest_rate=Decimal("0.00"),
            interest_calculation_per_year=1,
        )
        self.stdout.write(f"  Created account types: {savings.name}, {current.name}")

        # Admin superuser
        admin = User.objects.create_superuser(
            email="admin@bank.com",
            password="admin123",
            first_name="Admin",
            last_name="User",
        )
        acct_no = settings.ACCOUNT_NUMBER_START_FROM
        UserBankAccount.objects.create(
            user=admin,
            account_type=current,
            account_no=acct_no,
            gender="M",
            birth_date=date(1990, 1, 1),
            balance=Decimal("1000000.00"),
            initial_deposit_date=date.today(),
        )
        self.stdout.write(f"  Created admin: admin@bank.com / admin123")

        # Demo users
        for i, data in enumerate(DEMO_USERS):
            user = User.objects.create_user(
                email=data["email"],
                password=PASSWORD,
                first_name=data["first_name"],
                last_name=data["last_name"],
            )
            account_type = savings if i % 2 == 0 else current
            UserBankAccount.objects.create(
                user=user,
                account_type=account_type,
                account_no=acct_no + i + 1,
                gender=data["gender"],
                birth_date=date(1985 + i, 6, 15),
                balance=data["balance"],
                initial_deposit_date=date.today(),
            )
            UserAddress.objects.create(
                user=user,
                street_address=f"{100 + i} Demo Street",
                city="Nairobi",
                postal_code=10000 + i,
                country="Kenya",
            )

        self.stdout.write(self.style.SUCCESS(
            f"  Created {len(DEMO_USERS)} demo users (password: {PASSWORD})"
        ))
        self.stdout.write(self.style.SUCCESS("Seed complete."))
