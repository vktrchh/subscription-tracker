from django.urls import path
from reports.views import MonthlyDynamicsView

urlpatterns = [
    path("dynamics/", MonthlyDynamicsView.as_view(), name="monthly-dynamics"),
]