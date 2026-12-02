from allauth.account.decorators import secure_admin_login
from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import RedirectView
from django.contrib.staticfiles.storage import staticfiles_storage
from django.conf import settings
from django.conf.urls.static import static

admin.site.login = secure_admin_login(admin.site.login)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('dashboard/accounts/', include('allauth.urls')),
    path('dashboard/', include('learning.urls')),
    path('', include("landing.urls")),
    path("favicon.ico", RedirectView.as_view(
        url=staticfiles_storage.url("favicon.ico")),),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
