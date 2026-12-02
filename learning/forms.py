from django import forms


class QuizForm(forms.Form):
    submission_id = forms.UUIDField(widget=forms.HiddenInput)

    def __init__(self, questions, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.questions = questions
        for question in questions:
            self.fields[f"q_{question.pk}"] = forms.TypedChoiceField(
                label=question.prompt,
                choices=list(enumerate(question.options, start=1)),
                widget=forms.RadioSelect,
                coerce=int,
            )

    def question_fields(self):
        return [(question, self[f"q_{question.pk}"]) for question in self.questions]

    def grade(self):
        review = []
        for question in self.questions:
            selected = self.cleaned_data[f"q_{question.pk}"]
            review.append({
                "prompt": question.prompt,
                "selected": question.options[selected - 1],
                "answer": question.options[question.correct_option - 1],
                "correct": selected == question.correct_option,
            })
        return sum(item["correct"] for item in review), review
