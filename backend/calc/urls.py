from django.urls import path
import views

urlpatterns = [
    path("summary", views.summary),
    path("forecast", views.forecast),
    path("calendar", views.calendar),
]