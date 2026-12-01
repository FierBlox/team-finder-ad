from django import forms

from team_finder.forms import GithubUrlFormMixin

from .models import Project


class ProjectForm(GithubUrlFormMixin, forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
