import json
from http import HTTPStatus

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from team_finder.utils import get_page_object
from .constants import SKILLS_SEARCH_LIMIT
from .forms import LoginForm, ProfileEditForm, RegistrationForm
from .models import Skill, UserSkill

User = get_user_model()

LOGIN_ERROR = "Неверный имейл или пароль"
REGISTER_ERROR = "Проверьте правильность заполнения полей"


def user_profile(request, user_id):
    user = get_object_or_404(User, id=user_id)
    return render(request, "users/user_details.html", {"user": user})


def user_list(request):
    skill_name = request.GET.get("skill", "").strip()
    participants = User.objects.all()

    if skill_name:
        participants = participants.filter(
            user_skills__skill__name__iexact=skill_name
        ).distinct()

    context = {
        "page_obj": get_page_object(participants, request),
        "active_skill": skill_name,
        "skills": Skill.objects.all(),
    }
    return render(request, "users/participants.html", context)


@login_required
@require_http_methods(["GET"])
def search_skills(request):
    query = request.GET.get("q", "").strip()
    skills = Skill.objects.filter(name__istartswith=query)
    skills = skills[:SKILLS_SEARCH_LIMIT]
    return JsonResponse(list(skills.values("id", "name")), safe=False)


@login_required
@require_http_methods(["POST"])
def add_skill(request, user_id):
    if request.user.id != user_id:
        return JsonResponse(
            {"error": "Нельзя добавить навык другому пользователю"},
            status=HTTPStatus.FORBIDDEN,
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Неверный формат данных"}, status=HTTPStatus.BAD_REQUEST
        )

    skill_id = data.get("skill_id")
    name = str(data.get("name") or "").strip()
    if skill_id is not None:
        skill = get_object_or_404(Skill, id=skill_id)
        created = False
    elif name:
        skill, created = Skill.objects.get_or_create(
            name__iexact=name, defaults={"name": name}
        )
    else:
        return JsonResponse(
            {"error": "Нужно передать skill_id или name"},
            status=HTTPStatus.BAD_REQUEST,
        )

    _, added = UserSkill.objects.get_or_create(user=request.user, skill=skill)
    return JsonResponse(
        {"skill_id": skill.id, "created": created, "added": added}
    )


@login_required
@require_http_methods(["POST"])
def remove_skill(request, user_id, skill_id):
    if request.user.id != user_id:
        return JsonResponse(
            {"error": "Нельзя удалить навык другого пользователя"},
            status=HTTPStatus.FORBIDDEN,
        )
    user_skill = get_object_or_404(
        UserSkill, user=request.user, skill_id=skill_id
    )
    user_skill.delete()
    return JsonResponse({"success": True})


def register_view(request):
    form = RegistrationForm(request.POST or None)
    if not form.is_valid():
        context = {"form": form}
        if form.is_bound:
            context["error"] = REGISTER_ERROR
        return render(request, "users/register.html", context)
    user = form.save()
    authenticated_user = authenticate(
        username=user.username, password=form.cleaned_data["password"]
    )
    if not authenticated_user:
        return redirect("login")
    login(request, authenticated_user)
    return redirect("projects:project_list")


def login_view(request):
    form = LoginForm(request.POST or None)
    if not form.is_valid():
        return render(request, "users/login.html", {"form": form})
    user = User.objects.filter(email=form.cleaned_data["email"]).first()
    authenticated_user = user and authenticate(
        username=user.username, password=form.cleaned_data["password"]
    )
    if not authenticated_user:
        form.add_error(None, LOGIN_ERROR)
        return render(request, "users/login.html", {"form": form})
    login(request, authenticated_user)
    return redirect("projects:project_list")


def logout_view(request):
    logout(request)
    return redirect("projects:project_list")


@login_required
def edit_profile_view(request):
    form = ProfileEditForm(
        request.POST or None, request.FILES or None, instance=request.user
    )
    if not form.is_valid():
        return render(request, "users/edit_profile.html", {"form": form})
    form.save()
    return redirect("users:profile", user_id=request.user.id)


@login_required
def change_password_view(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if not form.is_valid():
        return render(request, "users/change_password.html", {"form": form})
    form.save()
    messages.success(request, "Пароль успешно изменён")
    return redirect("users:profile", user_id=request.user.id)
