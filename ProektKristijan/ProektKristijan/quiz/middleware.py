from __future__ import annotations

from django.http import HttpResponse
from django.urls import reverse
from django.utils.deprecation import MiddlewareMixin


class ActiveQuizBlockMiddleware(MiddlewareMixin):
    """Prevent navigation away from an active quiz attempt.

    If the user has an active timed attempt (identified by quiz session
    keys), block navigation to other pages (home, leaderboard, logout,
    etc.) and show a polite popup asking them to submit first.

    This complements the client-side navbar guard so that users cannot
    bypass the restriction by opening links in a new tab or disabling JS.
    """

    ALLOWED_URL_NAMES = {"take_test", "test_result"}

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Ignore static/media/admin endpoints.
        path = request.path_info or ""
        if path.startswith("/static/") or path.startswith("/admin/"):
            return None

        # Active quiz attempt is present when these session keys exist.
        has_active_quiz = bool(request.session.get("question_ids") and request.session.get("start_time"))
        if not has_active_quiz:
            return None

        match = getattr(request, "resolver_match", None)
        url_name = getattr(match, "url_name", None)
        if url_name in self.ALLOWED_URL_NAMES:
            return None

        quiz_url = reverse("quiz:take_test")
        message = "Те молиме прво предај ги одговорите за да се зачува твојот тековен обид."
        html = f"""<!DOCTYPE html>
<html lang=\"en\">
<head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"></head>
<body>
<script>
  alert({message!r});
  window.location.replace({quiz_url!r});
</script>
</body>
</html>"""
        return HttpResponse(html)
