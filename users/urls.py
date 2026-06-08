from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, SignUpView, LoginView, AccountViewSet, TransactionViewSet, send_email

router = DefaultRouter()
router.register(r"users", UserViewSet, basename='users')
router.register(r"accounts", AccountViewSet, basename='accounts')
router.register(r"transactions", TransactionViewSet, basename='transactions')

urlpatterns = router.urls + [
    path("auth/signup", SignUpView.as_view(), name="signup"),
    path("auth/login", LoginView.as_view(), name="login"),
    path("email/send", send_email, name="send-email"),
]
