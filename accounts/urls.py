from django.urls import path
from .views import AdminOnlyCheckView, CurrentUserView

urlpatterns = [
    path('me/', CurrentUserView.as_view(), name='current-user'),
    path('admin-check/', AdminOnlyCheckView.as_view(), name='admin-check'),
]