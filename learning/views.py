from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Exists, OuterRef, Q, Sum
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from .forms import QuizForm
from .models import Article, Attempt, Bookmark, Quiz


def learner_view(view):
    return never_cache(login_required(view))


def published_articles():
    return Article.objects.filter(published=True).select_related("topic")


def page(request, records):
    return Paginator(records, 18).get_page(request.GET.get("page"))


@learner_view
@require_safe
def home(request):
    return render(request, "learning/home.html", {
        "articles": published_articles()[:6],
        "quizzes": Quiz.objects.visible_to(request.user)[:6],
    })


@learner_view
@require_safe
def articles(request):
    query = request.GET.get("q", "").strip()[:120]
    records = published_articles()
    if query:
        records = records.filter(Q(title__icontains=query) | Q(summary__icontains=query) | Q(topic__name__icontains=query))
    return render(request, "learning/articles.html", {"page": page(request, records), "query": query})


@learner_view
@require_safe
def article(request, pk):
    item = get_object_or_404(published_articles(), pk=pk)
    return render(request, "learning/article.html", {
        "article": item,
        "saved": Bookmark.objects.filter(user=request.user, article=item).exists(),
        "quizzes": Quiz.objects.visible_to(request.user).filter(article=item),
    })


@learner_view
@require_POST
def bookmark(request, pk):
    item = get_object_or_404(published_articles(), pk=pk)
    if request.POST.get("action") == "remove":
        Bookmark.objects.filter(user=request.user, article=item).delete()
    else:
        Bookmark.objects.get_or_create(user=request.user, article=item)
    return redirect("learning:article", pk=pk)


@learner_view
@require_safe
def bookmarks(request):
    saved = Bookmark.objects.filter(user=request.user, article_id=OuterRef("pk"))
    records = published_articles().filter(Exists(saved))
    return render(request, "learning/articles.html", {"page": page(request, records), "saved_list": True})


@learner_view
@require_safe
def quizzes(request):
    records = Quiz.objects.visible_to(request.user).select_related("article")
    return render(request, "learning/quizzes.html", {"page": page(request, records)})


@learner_view
@require_http_methods(["GET", "POST"])
def quiz(request, pk):
    if request.method == "POST":
        # Start the SQLite write transaction before reading prior attempts so
        # concurrent requests cannot both claim a single attempt or first-pass XP.
        with transaction.atomic():
            item = get_object_or_404(Quiz.objects.visible_to(request.user), pk=pk)
            previous = Attempt.objects.filter(user=request.user, quiz=item)
            if not item.allow_retake and (attempt := previous.first()):
                return redirect("learning:result", pk=attempt.pk)
            form = QuizForm(list(item.questions.all()), request.POST)
            if form.is_valid():
                submission_id = form.cleaned_data["submission_id"]
                if attempt := previous.filter(submission_id=submission_id).first():
                    return redirect("learning:result", pk=attempt.pk)
                correct, review = form.grade()
                percent = correct * 100 // len(review)
                passed = percent > 50
                points = item.max_xp * percent // 100 if passed and not previous.filter(passed=True).exists() else 0
                attempt = previous.create(
                    user=request.user, quiz=item, submission_id=submission_id,
                    correct=correct, question_count=len(review), passed=passed, xp_awarded=points, review=review,
                )
                return redirect("learning:result", pk=attempt.pk)
        return render(request, "learning/quiz.html", {"quiz": item, "form": form}, status=400)

    item = get_object_or_404(Quiz.objects.visible_to(request.user), pk=pk)
    if not item.allow_retake:
        attempt = Attempt.objects.filter(user=request.user, quiz=item).first()
        if attempt:
            return redirect("learning:result", pk=attempt.pk)
    form = QuizForm(list(item.questions.all()), initial={"submission_id": uuid4()})
    return render(request, "learning/quiz.html", {"quiz": item, "form": form})


@learner_view
@require_safe
def question_media(request, pk, question_id):
    item = get_object_or_404(Quiz.objects.visible_to(request.user), pk=pk)
    question = get_object_or_404(item.questions, pk=question_id)
    if not question.media_type:
        raise Http404("No quiz media")
    try:
        attachment = question.media.open("rb")
    except FileNotFoundError as error:
        raise Http404("Quiz media is missing") from error
    return FileResponse(attachment, content_type=question.media_type)


@learner_view
@require_safe
def attempts(request):
    records = Attempt.objects.filter(user=request.user).select_related("quiz").defer("review")
    return render(request, "learning/attempts.html", {"page": page(request, records)})


@learner_view
@require_safe
def result(request, pk):
    attempt = get_object_or_404(Attempt.objects.filter(user=request.user).select_related("quiz"), pk=pk)
    quiz_available = Quiz.objects.visible_to(request.user).filter(pk=attempt.quiz_id).exists()
    return render(request, "learning/result.html", {
        "attempt": attempt,
        "review": attempt.review if quiz_available and attempt.quiz.show_answers else (),
        "can_retake": quiz_available and attempt.quiz.allow_retake,
    })


@learner_view
@require_safe
def leaderboard(request):
    learners = get_user_model().objects.filter(is_active=True, learning_attempts__xp_awarded__gt=0)
    ranked = learners.values("username").annotate(xp=Sum("learning_attempts__xp_awarded")).order_by("-xp", "username")
    return render(request, "learning/leaderboard.html", {"ranked": ranked[:50]})
