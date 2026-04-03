from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from datetime import date, timedelta

from records.models import FinancialRecord
from users.permissions import IsAnalystOrAdmin


class SummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False)
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False)

        # calculate totals
        income_data = records.filter(type='income').aggregate(total=Sum('amount'))
        expense_data = records.filter(type='expense').aggregate(total=Sum('amount'))

        total_income = income_data['total'] or 0
        total_expense = expense_data['total'] or 0
        net = total_income - total_expense

        return Response({
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'net_balance': float(net),
            'total_records': records.count()
        })


class CategorySummaryView(APIView):
    # only analysts and admins
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        user = request.user

        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False)
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False)

        income_by_cat = records.filter(type='income').values('category').annotate(
            total=Sum('amount'),
            count=Count('id')
        ).order_by('-total')

        expense_by_cat = records.filter(type='expense').values('category').annotate(
            total=Sum('amount'),
            count=Count('id')
        ).order_by('-total')

        return Response({
            'income_by_category': list(income_by_cat),
            'expense_by_category': list(expense_by_cat),
        })


class MonthlyTrendsView(APIView):
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        user = request.user

        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False)
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False)

        # group by month and type
        data = records.annotate(month=TruncMonth('record_date')).values('month', 'type').annotate(
            total=Sum('amount')
        ).order_by('month')

        # restructure so each month has income and expense together
        monthly = {}
        for item in data:
            m = item['month'].strftime('%Y-%m')
            if m not in monthly:
                monthly[m] = {'month': m, 'income': 0, 'expense': 0}
            monthly[m][item['type']] = float(item['total'])

        return Response(list(monthly.values()))


class RecentActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from records.serializers import RecordSerializer

        user = request.user
        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False)[:10]
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False)[:10]

        serializer = RecordSerializer(records, many=True)
        return Response(serializer.data)


class WeeklyTrendsView(APIView):
    permission_classes = [IsAuthenticated, IsAnalystOrAdmin]

    def get(self, request):
        from django.db.models.functions import TruncWeek

        user = request.user
        eight_weeks_ago = date.today() - timedelta(weeks=8)

        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False, record_date__gte=eight_weeks_ago)
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False, record_date__gte=eight_weeks_ago)

        data = records.annotate(week=TruncWeek('record_date')).values('week', 'type').annotate(
            total=Sum('amount')
        ).order_by('week')

        weekly = {}
        for item in data:
            w = item['week'].strftime('%Y-%m-%d')
            if w not in weekly:
                weekly[w] = {'week': w, 'income': 0, 'expense': 0}
            weekly[w][item['type']] = float(item['total'])

        return Response(list(weekly.values()))
