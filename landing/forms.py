from django import forms

from .models import Apply


class AdmissionsForm(forms.ModelForm):
    """Keep dates consistent when staff edit admissions information."""

    class Meta:
        model = Apply
        fields = "__all__"

    def clean(self):
        data = super().clean()
        opens_on = data.get("opens_on")
        closes_on = data.get("closes_on")
        if opens_on and closes_on and closes_on < opens_on:
            self.add_error("closes_on", "The closing date must follow the opening date.")
        return data
