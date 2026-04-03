from django.urls import path
from .views import SummaryView, CategorySummaryView, MonthlyTrendsView, RecentActivityView, WeeklyTrendsView

urlpatterns = [
    path('summary/', SummaryView.as_view(), name='dashboard-summary'),
    path('categories/', CategorySummaryView.as_view(), name='category-summary'),
    path('trends/monthly/', MonthlyTrendsView.as_view(), name='monthly-trends'),
    path('trends/weekly/', WeeklyTrendsView.as_view(), name='weekly-trends'),
    path('recent/', RecentActivityView.as_view(), name='recent-activity'),
]
