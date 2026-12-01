from urllib.parse import urlparse

from django import forms

GITHUB_HOSTS = ("github.com", "www.github.com")


class GithubUrlFormMixin:
    """Проверяет, что поле github_url ведёт именно на GitHub."""

    def clean_github_url(self):
        url = self.cleaned_data["github_url"]
        if url and urlparse(url).hostname not in GITHUB_HOSTS:
            raise forms.ValidationError("Ссылка должна вести на GitHub")
        return url
