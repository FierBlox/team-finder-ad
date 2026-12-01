from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from team_finder.utils import get_page_object
from .constants import STATUS_CLOSED, STATUS_OPEN
from .forms import ProjectForm
from .models import Project


def project_list_view(request):
    projects = Project.objects.select_related("owner")
    page_obj = get_page_object(projects, request)
    return render(
        request, "projects/project_list.html", {"page_obj": page_obj}
    )


@login_required
def create_project_view(request):
    form = ProjectForm(request.POST or None)
    if not form.is_valid():
        return render(
            request,
            "projects/create_project.html",
            {"form": form, "is_edit": False},
        )
    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)
    return redirect("projects:detail", project_id=project.id)


def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    return render(
        request, "projects/project_details.html", {"project": project}
    )


@login_required
def edit_project_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user:
        return redirect("projects:detail", project_id=project.id)
    form = ProjectForm(request.POST or None, instance=project)
    if not form.is_valid():
        return render(
            request,
            "projects/create_project.html",
            {"form": form, "is_edit": True},
        )
    form.save()
    return redirect("projects:detail", project_id=project.id)


@login_required
@require_http_methods(["POST"])
def complete_project_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user:
        return redirect("projects:detail", project_id=project.id)
    if project.status != STATUS_OPEN:
        return JsonResponse(
            {"status": "error", "message": "Проект уже завершён"},
            status=HTTPStatus.BAD_REQUEST,
        )
    project.status = STATUS_CLOSED
    project.save()
    return JsonResponse({"status": "ok", "project_status": project.status})


@login_required
@require_http_methods(["POST"])
def toggle_participate(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    user = request.user

    if project.owner == user:
        return JsonResponse(
            {
                "status": "error",
                "message": "Автор не может отказаться от участия "
                "в своём проекте",
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    is_participant = project.participants.filter(id=user.id).exists()
    if is_participant:
        project.participants.remove(user)
    else:
        project.participants.add(user)

    return JsonResponse({"status": "ok", "participant": not is_participant})
