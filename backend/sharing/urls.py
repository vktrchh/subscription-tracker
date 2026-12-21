from django.urls import path

from . import views


urlpatterns = [
    path("shared", views.shared_list),
    path("subscriptions/<int:subscription_id>/share", views.make_shared),
    path("subscriptions/<int:subscription_id>/members", views.invite),
    path(
        "subscriptions/<int:subscription_id>/members/<int:user_id>",
        views.remove_member,
    ),
    path("subscriptions/<int:subscription_id>/leave", views.leave),
    path("subscriptions/<int:subscription_id>/split", views.set_split),
    path("invitations/<int:invitation_id>/accept", views.accept),
    path("invitations/<int:invitation_id>/decline", views.decline),
]