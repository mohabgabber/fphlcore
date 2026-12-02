from django import forms
from django.contrib import admin

from .models import Article, Attempt, Question, Quiz, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "published", "updated_at")
    list_filter = ("published", "topic")
    list_select_related = ("topic",)
    search_fields = ("title", "summary")
    autocomplete_fields = ("author", "topic")


class QuizMediaInput(forms.ClearableFileInput):
    template_name = "learning/admin_quiz_media.html"

    def is_initial(self, value):
        return bool(value)


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = "__all__"
        widgets = {"media": QuizMediaInput}


class QuestionInline(admin.StackedInline):
    model = Question
    form = QuestionForm
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "published", "private", "allow_retake", "max_xp")
    list_filter = ("published", "private")
    search_fields = ("title",)
    autocomplete_fields = ("article", "allowed_learners")
    inlines = (QuestionInline,)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("quiz", "user", "correct", "question_count", "passed", "xp_awarded", "submitted_at")
    list_select_related = ("quiz", "user")
    list_filter = ("passed",)
    search_fields = ("quiz__title", "user__username")
    fields = ("quiz", "user", "correct", "question_count", "passed", "xp_awarded", "submitted_at")
    readonly_fields = fields

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
