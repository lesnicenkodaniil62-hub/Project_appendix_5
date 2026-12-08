from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request


class IsModerator(BasePermission):
    """Проверяет, является ли пользователь модератором."""

    def has_permission(self, request: Request, view: Any) -> bool:
        # Явное приведение к bool для mypy / Explicit bool cast for mypy
        return bool(request.user.groups.filter(name="Модераторы").exists())


class IsOwner(BasePermission):
    """Проверяет, является ли пользователь владельцем объекта."""

    def has_object_permission(self, request: Request, view: Any, obj: Any) -> bool:
        # Проверка для Course и Lesson / Check for Course and Lesson
        if hasattr(obj, "owner"):
            return bool(obj.owner == request.user)
        # Проверка для User / Check for User
        if hasattr(obj, "email"):
            return bool(obj == request.user)
        return False


class IsOwnerOrModerator(BasePermission):
    """Проверяет, является ли пользователь владельцем ИЛИ модератором."""

    def has_permission(self, request: Request, view: Any) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: Any, obj: Any) -> bool:
        # Модераторы могут редактировать любые объекты / Moderators can edit any objects
        if bool(request.user.groups.filter(name="Модераторы").exists()):
            return True
        # Обычные пользователи могут редактировать только свои объекты
        # Regular users can edit only their own objects
        if hasattr(obj, "owner"):
            return bool(obj.owner == request.user)
        if hasattr(obj, "email"):
            return bool(obj == request.user)
        return False


class IsNotModerator(BasePermission):
    """Проверяет, что пользователь НЕ является модератором."""

    def has_permission(self, request: Request, view: Any) -> bool:
        # Явное приведение к bool для mypy / Explicit bool cast for mypy
        is_moderator: bool = bool(request.user.groups.filter(name="Модераторы").exists())
        return not is_moderator
