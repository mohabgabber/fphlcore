from django.utils import translation


def english_workspace(get_response):
    def middleware(request):
        # Allauth forms, messages, and account emails use the workspace language.
        if request.path_info.startswith("/dashboard/") or request.path_info == "/admin/login/":
            with translation.override("en"):
                response = get_response(request)
                response.headers.setdefault("Content-Language", "en")
                return response
        return get_response(request)

    return middleware
