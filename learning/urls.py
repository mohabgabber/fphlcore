from django.urls import path

from . import views


app_name = "learning"
urlpatterns = [
    path("", views.home, name="home"),
    path("articles/", views.articles, name="articles"),
    path("articles/<uuid:pk>/", views.article, name="article"),
    path("articles/<uuid:pk>/bookmark/", views.bookmark, name="bookmark"),
    path("bookmarks/", views.bookmarks, name="bookmarks"),
    path("quizzes/", views.quizzes, name="quizzes"),
    path("quizzes/<uuid:pk>/", views.quiz, name="quiz"),
    path("quizzes/<uuid:pk>/media/<int:question_id>/", views.question_media, name="question-media"),
    path("attempts/", views.attempts, name="attempts"),
    path("attempts/<uuid:pk>/", views.result, name="result"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
]
