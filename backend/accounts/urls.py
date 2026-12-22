from django.urls import path

from accounts.views import (
    CsrfView,
    RegisterView,
    LoginView,
    LogoutView,
    MeView,
)


urlpatterns = [
    path("auth/csrf", CsrfView.as_view()),
    path("auth/register", RegisterView.as_view()),
    path("auth/login", LoginView.as_view()),
    path("auth/logout", LogoutView.as_view()),
    path("me", MeView.as_view()),
]