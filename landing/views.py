from django.shortcuts import get_object_or_404, render
from django.views import View
from django.utils.timezone import localdate

from .models import Apply as Admissions, Event, Faq, Research, Subject, Team


class Land(View):
    def get(self, request):
        return render(request, "landing/land.html", {
            "subjects": Subject.objects.filter(home=True).order_by("year", "term", "name")[:4],
            "research": Research.objects.all()[:4],
            "faq": Faq.objects.all()[:5],
        })


class About(View):
    def get(self, request):
        return render(request, "landing/about.html", {"team": Team.objects.all()})


class ResearchView(View):
    def get(self, request):
        return render(request, "landing/research.html", {"research": Research.objects.all()})


class ResearchDetail(View):
    def get(self, request, pk):
        work = get_object_or_404(Research, pk=pk)
        return render(request, "landing/research-detail.html", {"work": work})


class Apply(View):
    def get(self, request):
        admission = Admissions.objects.order_by("-closes_on", "id").first()
        today = localdate()
        if admission is None:
            status = "unannounced"
        elif admission.closes_on and admission.closes_on < today:
            status = "closed"
        elif admission.opens_on and today < admission.opens_on:
            status = "upcoming"
        else:
            status = "open"
        return render(request, "landing/apply.html", {"admission": admission, "admission_status": status})


class Study(View):
    def get(self, request):
        subjects = Subject.objects.order_by("year", "term", "name")
        return render(request, "landing/study.html", {"subjects": subjects})


class Events(View):
    def get(self, request):
        events = Event.objects.order_by("-date", "name")
        return render(request, "landing/events.html", {"events": events})


class EventDetail(View):
    def get(self, request, id):
        event = get_object_or_404(Event, pk=id)
        return render(request, "landing/event-detail.html", {"event": event})
