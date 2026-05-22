from rest_framework import serializers
from .models import User, Account, Transaction
from .utils import hash_password


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['Id', 'first_name', 'last_name', 'email', 'dob', 'phone_number']


class SignUpSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=10)
    dob = serializers.DateField()
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Phone number already exists.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        validated_data['password'] = hash_password(password)
        return User.objects.create(**validated_data)


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = ['id', 'name', 'account_type', 'balance', 'currency', 'created_at']
        read_only_fields = ['id', 'balance', 'created_at']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_type', 'amount', 'description', 'balance_after', 'created_at']
        read_only_fields = ['id', 'balance_after', 'created_at']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value
