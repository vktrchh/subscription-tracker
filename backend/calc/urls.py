from django.urls import path

from . import views


urlpatterns = [
    path("summary", views.summary, name="calc-summary"),
    path("forecast", views.forecast, name="calc-forecast"),
    path("calendar", views.calendar, name="calc-calendar"),
    path("settings/limit", views.update_limit, name="calc-limit"),
]