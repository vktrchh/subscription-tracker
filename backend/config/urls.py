from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)
from core.presentation.health import HealthCheckView

urlpatterns = [
    path(
        "api/v1/health/",
        HealthCheckView.as_view(),
        name="health",
    ),
    path("admin/", admin.site.urls),

    # API v1
    path("api/v1/", include("calc.urls")),
    path("api/v1/", include("accounts.urls")),
    path("api/v1/", include("sharing.urls")),
    path(
        "api/v1/reports/",
        include("reports.presentation.urls"),
    ),

    # OpenAPI schema
    path(
        "api/v1/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    # Swagger UI
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
