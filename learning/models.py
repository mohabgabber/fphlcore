from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.files.storage import storages
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Exists, OuterRef, Q


QUIZ_MEDIA_TYPES = {
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "png": "image/png",
    "mp3": "audio/mpeg",
    "mp4": "video/mp4",
}


def quiz_media_storage():
    return storages["quiz_media"]


def quiz_media_name(question, filename):
    return f"quizzes/{question.quiz_id}/{uuid4().hex}{Path(filename).suffix.lower()}"


class Topic(models.Model):
    name = models.CharField(max_length=120, unique=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Article(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name="articles")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=300)
    summary = models.CharField(max_length=500)
    body = models.TextField(help_text="Basic HTML is supported. Unsafe markup is removed when displayed.")
    published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at", "id")

    def __str__(self):
        return self.title


class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_bookmarks")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("user", "article"), name="learning_unique_bookmark"),
        ]


class QuizQuerySet(models.QuerySet):
    def visible_to(self, user):
        invitations = Quiz.allowed_learners.through.objects.filter(quiz_id=OuterRef("pk"), user_id=user.pk)
        return self.filter(
            Q(private=False) | Exists(invitations),
            Q(article__isnull=True) | Q(article__published=True),
            Exists(Question.objects.filter(quiz_id=OuterRef("pk"))),
            published=True,
        )


class Quiz(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    article = models.ForeignKey(Article, on_delete=models.SET_NULL, related_name="quizzes", null=True, blank=True)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    published = models.BooleanField(default=False, db_index=True)
    private = models.BooleanField(default=False)
    allowed_learners = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="assigned_quizzes", blank=True)
    allow_retake = models.BooleanField(default=True)
    show_answers = models.BooleanField(default=True)
    max_xp = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = QuizQuerySet.as_manager()

    class Meta:
        ordering = ("-created_at", "id")
        verbose_name_plural = "quizzes"

    def __str__(self):
        return self.title


class Question(models.Model):
    class Option(models.IntegerChoices):
        A = 1, "A"
        B = 2, "B"
        C = 3, "C"
        D = 4, "D"

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    prompt = models.CharField(max_length=1000)
    option_a = models.CharField(max_length=1000)
    option_b = models.CharField(max_length=1000)
    option_c = models.CharField(max_length=1000)
    option_d = models.CharField(max_length=1000)
    correct_option = models.PositiveSmallIntegerField(choices=Option.choices)
    media = models.FileField(
        blank=True,
        storage=quiz_media_storage,
        upload_to=quiz_media_name,
        validators=[FileExtensionValidator(QUIZ_MEDIA_TYPES)],
    )
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position", "id")
        constraints = [
            models.CheckConstraint(condition=Q(correct_option__in=(1, 2, 3, 4)), name="learning_valid_option"),
        ]

    @property
    def options(self):
        return (self.option_a, self.option_b, self.option_c, self.option_d)

    @property
    def media_type(self):
        return QUIZ_MEDIA_TYPES.get(Path(self.media.name).suffix.lower().lstrip("."), "") if self.media else ""

    def __str__(self):
        return self.prompt


class Attempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    submission_id = models.UUIDField(editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.PROTECT, related_name="attempts")
    correct = models.PositiveIntegerField()
    question_count = models.PositiveIntegerField()
    passed = models.BooleanField()
    xp_awarded = models.PositiveIntegerField(default=0)
    review = models.JSONField(default=list)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-submitted_at", "id")
        constraints = [
            models.UniqueConstraint(fields=("user", "quiz", "submission_id"), name="learning_unique_submission"),
            models.CheckConstraint(
                condition=Q(question_count__gt=0, correct__lte=models.F("question_count")),
                name="learning_valid_attempt_score",
            ),
        ]

    @property
    def percent(self):
        return self.correct * 100 // self.question_count

    def __str__(self):
        return f"{self.quiz}: {self.correct}/{self.question_count}"
