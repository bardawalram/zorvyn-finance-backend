from django.urls import path
from .views import UserListView, UserDetailView

# user management - admin only
urlpatterns = [
    path('', UserListView.as_view(), name='user-list'),
    path('<int:pk>/', UserDetailView.as_view(), name='user-detail'),
]
