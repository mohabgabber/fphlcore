import re
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import InMemoryStorage
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Article, Attempt, Bookmark, Question, Quiz, Topic


@override_settings(SECURE_SSL_REDIRECT=False)
class LearningTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.learner = get_user_model().objects.create_user(username="learner", email="learner@example.test")
        cls.other = get_user_model().objects.create_user(username="other", email="other@example.test")
        cls.topic = Topic.objects.create(name="Forensic phonetics")
        cls.article = Article.objects.create(
            topic=cls.topic, title="Published lesson", summary="Listening practice",
            body='<p>Safe <strong>article</strong></p><script>unsafeMarker()</script>', published=True,
        )
        cls.quiz = Quiz.objects.create(title="Practice test", article=cls.article, published=True, max_xp=30)
        cls.question = Question.objects.create(
            quiz=cls.quiz, prompt="Identify the sound", option_a="Answer A", option_b="Answer B",
            option_c="Answer C", option_d="Answer D", correct_option=2,
        )

    def setUp(self):
        self.client.force_login(self.learner)

    def submit(self, answer=2, *, submission_id=None):
        return self.client.post(reverse("learning:quiz", args=[self.quiz.pk]), {
            "submission_id": submission_id or uuid4(), f"q_{self.question.pk}": answer,
        })

    def test_public_site_and_learner_login_are_separate(self):
        anonymous = Client()
        self.assertTemplateUsed(anonymous.get("/"), "landing/land.html")
        self.assertTemplateUsed(anonymous.get("/en/"), "landing/english.html")
        self.assertRedirects(anonymous.get("/dashboard"), "/dashboard/", status_code=301, fetch_redirect_response=False)
        response = anonymous.get("/dashboard/")
        self.assertRedirects(response, f"{reverse('account_login')}?next=/dashboard/")
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertContains(self.client.get("/dashboard/"), self.article.title)
        admin_login = anonymous.get(reverse("admin:index"), follow=True)
        self.assertTemplateUsed(admin_login, "account/login.html")
        self.assertEqual(self.client.get(reverse("admin:login")).status_code, 403)

    def test_learning_and_account_pages_are_english(self):
        homepage = Client().get("/")
        self.assertContains(homepage, 'lang="ar" dir="rtl"')
        pages = (
            (self.client.get(reverse("learning:home")), "Learning dashboard"),
            (self.client.get(reverse("account_email")), "Email Addresses"),
            (Client().get(reverse("account_login")), "Sign In"),
        )
        for response, heading in pages:
            with self.subTest(heading=heading):
                self.assertEqual(response.headers["Content-Language"], "en")
                self.assertContains(response, 'lang="en" dir="ltr"')
                self.assertContains(response, heading)

    def test_published_article_search_and_sanitized_body(self):
        draft = Article.objects.create(topic=self.topic, title="Draft lesson", summary="Listening", body="Draft")
        response = self.client.get(reverse("learning:articles"), {"q": "listening"})
        self.assertContains(response, self.article.title)
        self.assertNotContains(response, draft.title)
        self.assertEqual(self.client.get(reverse("learning:article", args=[draft.pk])).status_code, 404)
        response = self.client.get(reverse("learning:article", args=[self.article.pk]))
        self.assertContains(response, "<strong>article</strong>", html=True)
        self.assertNotContains(response, "unsafeMarker")
        self.assertContains(response, reverse("learning:quiz", args=[self.quiz.pk]))

    def test_bookmark_requires_csrf_and_stays_with_the_user(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.learner)
        url = reverse("learning:bookmark", args=[self.article.pk])
        self.assertEqual(client.get(url).status_code, 405)
        self.assertEqual(client.post(url, {"action": "add"}).status_code, 403)
        client.get(reverse("learning:article", args=[self.article.pk]))
        token = client.cookies["csrftoken"].value
        for _ in range(2):
            self.assertEqual(client.post(url, {"action": "add", "csrfmiddlewaretoken": token}).status_code, 302)
        self.assertEqual(Bookmark.objects.filter(user=self.learner, article=self.article).count(), 1)
        self.assertContains(client.get(reverse("learning:bookmarks")), self.article.title)
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(reverse("learning:bookmarks")), self.article.title)
        client.post(url, {"action": "remove", "csrfmiddlewaretoken": token})
        self.assertFalse(Bookmark.objects.exists())

    def test_grading_history_idempotency_and_first_pass_xp(self):
        bad_response = self.submit(answer=8)
        self.assertEqual(bad_response.status_code, 400)
        self.assertFalse(Attempt.objects.exists())
        failure = self.submit(answer=1)
        self.assertContains(self.client.get(failure.url), "Answer B")
        key = uuid4()
        success = self.submit(submission_id=key)
        self.assertEqual(self.submit(submission_id=key).url, success.url)
        self.submit()
        attempts = Attempt.objects.filter(user=self.learner).order_by("submitted_at")
        self.assertEqual(list(attempts.values_list("passed", "xp_awarded")), [(False, 0), (True, 30), (True, 0)])
        self.assertContains(self.client.get(reverse("learning:attempts")), "100%")
        self.assertContains(self.client.get(reverse("learning:leaderboard")), "30")

    def test_attempts_and_hidden_answer_reviews_are_private(self):
        self.quiz.show_answers = False
        self.quiz.save(update_fields=["show_answers"])
        response = self.submit(answer=1)
        self.assertNotContains(self.client.get(response.url), "Answer B")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(response.url).status_code, 404)

    def test_nonrepeatable_quiz_keeps_first_attempt(self):
        self.quiz.allow_retake = False
        self.quiz.save(update_fields=["allow_retake"])
        first = self.submit(answer=1)
        self.assertEqual(self.submit().url, first.url)
        self.assertEqual(self.client.get(reverse("learning:quiz", args=[self.quiz.pk])).url, first.url)
        self.assertEqual(Attempt.objects.count(), 1)

    def test_assignment_controls_media_quiz_and_answer_review(self):
        self.quiz.private = True
        self.quiz.save(update_fields=["private"])
        quiz_url = reverse("learning:quiz", args=[self.quiz.pk])
        media_url = reverse("learning:question-media", args=[self.quiz.pk, self.question.pk])
        with patch.object(Question._meta.get_field("media"), "storage", InMemoryStorage()):
            question = Question.objects.get(pk=self.question.pk)
            question.media.save("speech.mp3", ContentFile(b"quiz-media-content"))
            self.assertNotContains(self.client.get(reverse("learning:quizzes")), self.quiz.title)
            self.assertEqual(self.client.get(quiz_url).status_code, 404)
            self.assertEqual(self.submit().status_code, 404)
            self.assertEqual(self.client.get(media_url).status_code, 404)
            self.quiz.allowed_learners.add(self.learner)
            self.assertContains(self.client.get(quiz_url), media_url)
            media = self.client.get(media_url)
            self.assertEqual(b"".join(media.streaming_content), b"quiz-media-content")
            self.assertEqual(media.headers["Content-Type"], "audio/mpeg")
            self.assertIn("no-store", media.headers["Cache-Control"])
            self.assertEqual(self.client.get(f"/media/{question.media.name}").status_code, 404)
            result = self.submit(answer=1)
            self.assertContains(self.client.get(result.url), "Answer B")
            self.quiz.allowed_learners.clear()
            self.assertNotContains(self.client.get(result.url), "Answer B")


@override_settings(
    SECURE_SSL_REDIRECT=False,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
class SharedAccountTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_signup_verification_learner_session_and_logout(self):
        password = "test-Phrase-91-Learn!"
        signup = self.client.post(reverse("account_signup"), {
            "username": "newlearner", "email": "newlearner@example.test",
            "password1": password, "password2": password,
        })
        self.assertEqual(signup.status_code, 302)
        address = EmailAddress.objects.get(email="newlearner@example.test")
        self.assertFalse(address.verified)
        self.assertNotIn("_auth_user_id", self.client.session)
        link = re.search(r"https?://[^\s]+/confirm-email/[^\s]+/", mail.outbox[0].body)
        self.assertIsNotNone(link)
        confirmation_url = urlsplit(link.group()).path
        self.assertTemplateUsed(self.client.get(confirmation_url), "account/email_confirm.html")
        self.client.post(confirmation_url)
        address.refresh_from_db()
        self.assertTrue(address.verified)
        response = self.client.post(reverse("account_login"), {"login": address.email, "password": password})
        self.assertRedirects(response, reverse("learning:home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), address.user_id)
        self.assertTemplateUsed(self.client.get(reverse("mfa_index")), "mfa/index.html")
        self.client.get(reverse("account_logout"))
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post(reverse("account_logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_verified_staff_uses_same_sign_in_as_learner(self):
        password = "staff-Phrase-91-Learn!"
        user = get_user_model().objects.create_superuser("editor", "editor@example.test", password)
        EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=True)
        response = self.client.post(reverse("account_login"), {
            "login": user.username, "password": password, "next": reverse("admin:learning_quiz_changelist"),
        })
        self.assertRedirects(response, reverse("admin:learning_quiz_changelist"))
        self.assertTemplateUsed(self.client.get(reverse("learning:home")), "learning/home.html")
