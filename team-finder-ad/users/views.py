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
    if len(query) < 2:
        skills = Skill.objects.none()
    else:
        skills = Skill.objects.filter(name__icontains=query)
        skills = skills[:SKILLS_SEARCH_LIMIT]
    data = {"skills": list(skills.values("id", "name"))}
    return JsonResponse(data)


@login_required
@require_http_methods(["POST"])
def add_skill(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Неверный формат данных"}, status=HTTPStatus.BAD_REQUEST
        )

    skill_name = data.get("skill_name", "").strip()
    if not skill_name:
        return JsonResponse(
            {"error": "Навык не может быть пустым"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if request.user.id != int(data.get("user_id")):
        return JsonResponse(
            {"error": "Нельзя добавить навык другому пользователю"},
            status=HTTPStatus.FORBIDDEN,
        )

    skill, _ = Skill.objects.get_or_create(
        name__iexact=skill_name, defaults={"name": skill_name}
    )
    user_skill, created = UserSkill.objects.get_or_create(
        user=request.user, skill=skill
    )

    if not created:
        return JsonResponse(
            {"error": "Этот навык уже добавлен"},
            status=HTTPStatus.BAD_REQUEST,
        )

    return JsonResponse({
        "success": True,
        "skill": {
            "id": skill.id,
            "name": skill.name,
            "user_skill_id": user_skill.id,
        },
    })


@login_required
@require_http_methods(["DELETE"])
def remove_skill(request, user_skill_id):
    user_skill = get_object_or_404(UserSkill, id=user_skill_id)
    if user_skill.user != request.user:
        return JsonResponse(
            {"error": "Нельзя удалить навык другого пользователя"},
            status=HTTPStatus.FORBIDDEN,
        )
    user_skill.delete()
    return JsonResponse({"success": True})


def register_view(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        authenticated_user = authenticate(
            username=user.username, password=form.cleaned_data["password"]
        )
        if authenticated_user:
            login(request, authenticated_user)
            return redirect("projects:project_list")
        return redirect("login")
    context = {"form": form}
    if form.is_bound:
        context["error"] = REGISTER_ERROR
    return render(request, "users/register.html", context)


def login_view(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        user = User.objects.filter(email=form.cleaned_data["email"]).first()
        authenticated_user = user and authenticate(
            username=user.username, password=form.cleaned_data["password"]
        )
        if authenticated_user:
            login(request, authenticated_user)
            return redirect("projects:project_list")
        form.add_error(None, LOGIN_ERROR)
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:project_list")


@login_required
def edit_profile_view(request):
    form = ProfileEditForm(
        request.POST or None, request.FILES or None, instance=request.user
    )
    if form.is_valid():
        form.save()
        return redirect("users:profile", user_id=request.user.id)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password_view(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Пароль успешно изменён")
        return redirect("users:profile", user_id=request.user.id)
    return render(request, "users/change_password.html", {"form": form})
