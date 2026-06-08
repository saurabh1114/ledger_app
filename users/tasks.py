from celery import shared_task
from ledger_project.celery import app


# Normal task — bound to this project's Celery app directly.
# Use when the task lives only in this app and you have a direct
# reference to the app instance.
@app.task(bind=True, max_retries=3)
def send_transaction_alert(self, user_email: str, transaction_type: str, amount: str, balance_after: str):
    """
    Fires after every transaction. Simulates sending an email alert
    to the account holder.
    """
    try:
        # Replace the print with an actual email/SMS call in production
        print(
            f"[ALERT] {transaction_type.upper()} of {amount} processed for {user_email}. "
            f"New balance: {balance_after}"
        )
        return {"status": "sent", "recipient": user_email}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


# Shared task — not tied to a specific app instance.
# Use for reusable tasks that may be called from multiple Django apps
# or from third-party packages that don't import the app directly.
@shared_task
def generate_monthly_summary(account_id: str):
    """
    Builds a 30-day credit/debit summary for an account.
    Can be triggered manually or scheduled via Celery Beat.
    """
    from django.utils import timezone
    from datetime import timedelta
    from decimal import Decimal
    from .models import Account, Transaction

    account = Account.objects.get(pk=account_id)
    since = timezone.now() - timedelta(days=30)
    transactions = Transaction.objects.filter(account=account, created_at__gte=since)

    total_credits = sum(
        (t.amount for t in transactions if t.transaction_type == 'credit'),
        Decimal('0.00')
    )
    total_debits = sum(
        (t.amount for t in transactions if t.transaction_type == 'debit'),
        Decimal('0.00')
    )

    summary = {
        'account_id': account_id,
        'account_name': account.name,
        'currency': account.currency,
        'period_days': 30,
        'total_credits': str(total_credits),
        'total_debits': str(total_debits),
        'net': str(total_credits - total_debits),
        'current_balance': str(account.balance),
    }
    print(f"[SUMMARY] {summary}")
    return summary


@shared_task
def send_daily_report():
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Sending daily report to all users...")
