from django.contrib.auth import get_user_model
from django.db import models

from .constants import (
    PROJECT_NAME_MAX_LENGTH,
    STATUS_CHOICES,
    STATUS_CLOSED,
    STATUS_MAX_LENGTH,
    STATUS_OPEN,
)

User = get_user_model()


class Project(models.Model):
    STATUS_OPEN = STATUS_OPEN
    STATUS_CLOSED = STATUS_CLOSED

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор",
    )
    name = models.CharField("Название", max_length=PROJECT_NAME_MAX_LENGTH)
    description = models.TextField("Описание", blank=True)
    github_url = models.URLField("Ссылка на GitHub", blank=True)
    status = models.CharField(
        "Статус",
        max_length=STATUS_MAX_LENGTH,
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
    )
    participants = models.ManyToManyField(
        User,
        related_name="participating_projects",
        blank=True,
        verbose_name="Участники",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"

    def __str__(self):
        return self.name
