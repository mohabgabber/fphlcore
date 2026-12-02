from datetime import timedelta
from uuid import uuid4

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.timezone import localdate

from .models import Apply, Research, Subject


class EditorialSiteTests(TestCase):
    def test_home_and_curriculum_use_rtl_and_group_subjects(self):
        Subject.objects.create(name="Acoustics", description="Signals", year=2, term=1, home=True)
        home = self.client.get(reverse("land"))
        self.assertContains(home, 'lang="ar" dir="rtl"')
        self.assertContains(home, "Acoustics")
        self.assertContains(self.client.get(reverse("english")), 'lang="en" dir="ltr"')
        self.assertContains(self.client.get(reverse("study")), "Signals")

    def test_research_preserves_safe_html_and_exposes_download(self):
        work = Research.objects.create(name="Speech", description="<p>Abstract</p><script>unsafe()</script>",
                                       file="research/speech.pdf")
        response = self.client.get(reverse("research-detail", args=[work.pk]))
        self.assertContains(response, "<p>Abstract</p>", html=True)
        self.assertContains(response, "research/speech.pdf")
        self.assertNotContains(response, "<script>")
        self.assertEqual(self.client.get(reverse("research-detail", args=[uuid4()])).status_code, 404)

    @override_settings(PUBLIC_CONTACT_EMAIL="admissions@example.org")
    def test_admissions_dates_control_application_link(self):
        today = localdate()
        record = Apply.objects.create(text="<p>Notice</p>", closes_on=today,
                                      application_url="https://example.org/apply")
        response = self.client.get(reverse("apply"))
        self.assertContains(response, "admissions@example.org")
        self.assertContains(response, "https://example.org/apply")
        record.closes_on = today - timedelta(days=1)
        record.save()
        self.assertNotContains(self.client.get(reverse("apply")), "https://example.org/apply")
