from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.Land.as_view(), name="land"),
    path("en/", TemplateView.as_view(template_name="landing/english.html"), name="english"),
    path("about/", views.About.as_view(), name="about"),
    path("apply/", views.Apply.as_view(), name="apply"),
    path("research/", views.ResearchView.as_view(), name="research"),
    path("subjects/", views.Study.as_view(), name="study"),
    path("events/", views.Events.as_view(), name="events"),
    path("event-detail/<uuid:id>", views.EventDetail.as_view(), name="event-detail"),
    path("research/<uuid:pk>/", views.ResearchDetail.as_view(), name="research-detail"),
]
