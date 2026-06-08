import logging
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view
from django.db import transaction as db_transaction
from .models import User, Account, Transaction
from .serializers import UserSerializer, SignUpSerializer, AccountSerializer, TransactionSerializer
from .utils import verify_password, generate_token
from .authentication import JWTAuthentication
from .tasks import send_transaction_alert, generate_monthly_summary
logger = logging.getLogger(__name__)
from celery import shared_task
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class SignUpView(APIView):
    def post(self, request: Request):
        serializer = SignUpSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request: Request):
        phone_number = request.data.get('phone_number')
        password = request.data.get('password')
        if not phone_number or not password:
            return Response({"error": "phone_number and password are required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            return Response({"error": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
        if not verify_password(password, user.password):
            return Response({"error": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
        token = generate_token(user.Id)
        return Response({"token": token, "user_id": str(user.Id)}, status=status.HTTP_200_OK)


class AccountViewSet(viewsets.ModelViewSet):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = AccountSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        account = serializer.save(user=self.request.user)
        generate_monthly_summary.delay(str(account.id))


class TransactionViewSet(viewsets.GenericViewSet,
                         viewsets.mixins.ListModelMixin,
                         viewsets.mixins.RetrieveModelMixin):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = TransactionSerializer

    def get_queryset(self):
        qs = Transaction.objects.filter(account__user=self.request.user)
        account_id = self.request.query_params.get('account_id')
        if account_id:
            qs = qs.filter(account__id=account_id)
        return qs

    def create(self, request):
        account_id = request.data.get('account_id')
        if not account_id:
            return Response({"error": "account_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        amount = serializer.validated_data['amount']
        transaction_type = serializer.validated_data['transaction_type']

        with db_transaction.atomic():
            try:
                account = Account.objects.select_for_update().get(pk=account_id, user=request.user)
            except Account.DoesNotExist:
                return Response({"error": "Account not found."}, status=status.HTTP_404_NOT_FOUND)

            if transaction_type == 'debit' and account.balance < amount:
                return Response({"error": "Insufficient balance."}, status=status.HTTP_400_BAD_REQUEST)

            account.balance += amount if transaction_type == 'credit' else -amount
            account.save()
            txn = serializer.save(account=account, balance_after=account.balance)

        send_transaction_alert.delay(
            request.user.email,
            transaction_type,
            str(amount),
            str(account.balance),
        )

        return Response(TransactionSerializer(txn).data, status=status.HTTP_201_CREATED)

@api_view(["POST"])
def send_email(request:Request):
    wait_to_send_email.delay()
    return Response({"message": "Email will be sent shortly."}, status=status.HTTP_200_OK)

@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def send_email(self):
    try:
        # TODO: replace with actual email sending logic
        raise ValueError("Email service unavailable")
    except Exception as exc:
        logger.warning("Attempt %d failed: %s. Retrying...", self.request.retries + 1, exc)
        if self.request.retries >= self.max_retries:
            logger.error("All retries exhausted. Email could not be sent.")
            return
        raise self.retry(exc=exc)
    
@shared_task()
def send_daily_report():
    logger.info("Sending daily report to all users...")    