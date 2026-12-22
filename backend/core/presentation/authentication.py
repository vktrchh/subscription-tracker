from rest_framework.authentication import SessionAuthentication


class SessionAuthenticationWith401(SessionAuthentication):
    def authenticate_header(self, request):
        return "Session"


class CsrfRequiredAuthentication(SessionAuthenticationWith401):
    def authenticate(self, request):
        self.enforce_csrf(request)
        return super().authenticate(request)