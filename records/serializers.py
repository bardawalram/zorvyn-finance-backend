from rest_framework import serializers
from .models import FinancialRecord


class RecordSerializer(serializers.ModelSerializer):
    # show user name in response instead of just id
    user_name = serializers.CharField(source='user.name', read_only=True)

    class Meta:
        model = FinancialRecord
        fields = [
            'id', 'user', 'user_name', 'amount', 'type',
            'category', 'record_date', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'user_name', 'created_at', 'updated_at']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('Amount must be greater than 0')
        return value

    def validate_type(self, value):
        if value not in ['income', 'expense']:
            raise serializers.ValidationError('Type must be either income or expense')
        return value


class RecordCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialRecord
        fields = ['amount', 'type', 'category', 'record_date', 'notes']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('Amount should be a positive number')
        return value

    def validate_type(self, value):
        if value not in ['income', 'expense']:
            raise serializers.ValidationError('Type must be income or expense')
        return value
