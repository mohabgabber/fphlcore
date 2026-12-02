from django.contrib import admin

from .forms import AdmissionsForm
from .models import Apply, Data, Event, Faq, Research, Road, Subject, Team


@admin.register(Apply)
class AdmissionsAdmin(admin.ModelAdmin):
    form = AdmissionsForm
    list_display = ("opens_on", "closes_on", "application_url")
    fieldsets = (
        (None, {"fields": ("text", "eligibility", "documents", "next_steps")}),
        ("Application window", {"fields": ("opens_on", "closes_on", "application_url")}),
    )


@admin.register(Research)
class ResearchAdmin(admin.ModelAdmin):
    list_display = ("name", "publish_date")
    search_fields = ("name",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "year", "term", "home")
    list_filter = ("year", "term", "home")
    search_fields = ("name",)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "date", "show")
    search_fields = ("name",)


admin.site.register([Faq, Team, Data, Road])
