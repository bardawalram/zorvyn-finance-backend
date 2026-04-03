from django.db import models
from django.conf import settings


TYPE_INCOME = 'income'
TYPE_EXPENSE = 'expense'

TYPE_CHOICES = [
    (TYPE_INCOME, 'Income'),
    (TYPE_EXPENSE, 'Expense'),
]

# some common categories, but user can type anything really
CATEGORY_CHOICES = [
    ('salary', 'Salary'),
    ('freelance', 'Freelance'),
    ('investment', 'Investment'),
    ('food', 'Food'),
    ('transport', 'Transport'),
    ('utilities', 'Utilities'),
    ('entertainment', 'Entertainment'),
    ('health', 'Health'),
    ('education', 'Education'),
    ('other', 'Other'),
]


class FinancialRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='records')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.CharField(max_length=50)
    record_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-record_date', '-created_at']

    def __str__(self):
        return f"{self.type} - {self.amount} ({self.category}) by {self.user.name}"
