from typing import Any

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsModerator, IsNotModerator, IsOwner, IsOwnerOrModerator

from .models import Course, Lesson, Subscription
from .paginators import MaterialsPagination
from .serializers import CourseSerializer, LessonSerializer
from .tasks import send_course_update_notification  # Импортируем Celery-задачу


class CourseViewSet(viewsets.ModelViewSet):
    """ViewSet для модели Course с разделением прав по action."""

    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = MaterialsPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["owner", "title"]
    ordering_fields = ["id", "title"]
    ordering = ["-id"]

    def get_permissions(self) -> list[permissions.BasePermission]:
        if self.action in ["list", "retrieve"]:
            self.permission_classes = [permissions.IsAuthenticated]
        elif self.action == "create":
            self.permission_classes = [permissions.IsAuthenticated, IsNotModerator]
        elif self.action in ["update", "partial_update"]:
            self.permission_classes = [permissions.IsAuthenticated, IsOwnerOrModerator]
        elif self.action == "destroy":
            self.permission_classes = [permissions.IsAuthenticated, IsNotModerator, IsOwner]
        return [permission() for permission in self.permission_classes]

    def perform_create(self, serializer: CourseSerializer) -> None:
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer: CourseSerializer) -> None:
        """
        Вызов задачи на отправку сообщения происходит в контроллере обновления курса:
        когда курс обновлен (serializer.save()), тем, кто подписан, отправляется письмо.
        """
        # 1. Сначала сохраняем изменения в БД / First save changes to DB
        instance = serializer.save()
        # 2. Вызываем Celery-задачу асинхронно через .delay() / Call Celery task async via .delay()
        send_course_update_notification.delay(instance.id)


class LessonListCreateAPIView(generics.ListCreateAPIView):
    """Generic-класс для получения списка уроков и создания нового урока."""

    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    pagination_class = MaterialsPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["course", "title"]
    ordering_fields = ["id", "title"]
    ordering = ["id"]

    def get_permissions(self) -> list[permissions.BasePermission]:
        if self.request.method == "GET":
            self.permission_classes = [permissions.IsAuthenticated]
        elif self.request.method == "POST":
            self.permission_classes = [permissions.IsAuthenticated, IsNotModerator]
        return [permission() for permission in self.permission_classes]

    def perform_create(self, serializer: LessonSerializer) -> None:
        serializer.save(owner=self.request.user)


class LessonRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner | IsModerator]

    def get_queryset(self) -> Any:
        user = self.request.user
        if user.groups.filter(name="Модераторы").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(owner=user)


class LessonUpdateAPIView(generics.UpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner | IsModerator]

    def get_queryset(self) -> Any:
        user = self.request.user
        if user.groups.filter(name="Модераторы").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(owner=user)

    # ДОБАВЛЕННЫЙ МЕТОД ДЛЯ ДОПОЛНИТЕЛЬНОГО ЗАДАНИЯ / ADDED METHOD FOR EXTRA TASK
    def perform_update(self, serializer: LessonSerializer) -> None:
        """
        При обновлении урока:
        1. Сохраняем изменения урока
        2. Обновляем updated_at у курса (чтобы проверка < 4 часов работала корректно)
        3. Вызываем задачу рассылки для курса
        """
        # 1. Сохраняем урок / Save lesson
        instance = serializer.save()
        # 2. Обновляем updated_at у курса / Update updated_at for the course
        course = instance.course
        course.updated_at = timezone.now()
        course.save(update_fields=["updated_at"])
        # 3. Вызываем задачу рассылки / Call notification task
        send_course_update_notification.delay(course.id)


class LessonDestroyAPIView(generics.DestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticated, IsNotModerator, IsOwner]

    def get_queryset(self) -> Any:
        user = self.request.user
        if user.groups.filter(name="Модераторы").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(owner=user)


class SubscriptionAPIView(APIView):
    """APIView для управления подпиской пользователя на курс (создание/удаление)."""

    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Управление подпиской на курс. Если подписка есть — удаляет её, если нет — создаёт.",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["course_id"],
            properties={
                "course_id": openapi.Schema(
                    type=openapi.TYPE_INTEGER, description="ID курса, на который нужно подписаться или отписаться"
                )
            },
        ),
        responses={
            200: openapi.Response(
                description="Успешная операция", examples={"application/json": {"message": "подписка добавлена"}}
            ),
            400: openapi.Response(description="Не указан course_id в теле запроса"),
            401: openapi.Response(description="Неавторизованный пользователь"),
            404: openapi.Response(description="Курс с указанным ID не найден"),
        },
    )
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        user = request.user
        course_id = request.data.get("course_id")
        if not course_id:
            return Response(
                {"error": "Необходимо указать course_id в теле запроса"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        course = get_object_or_404(Course, id=course_id)
        subs_item = Subscription.objects.filter(user=user, course=course)
        if subs_item.exists():
            subs_item.delete()
            message = "подписка удалена"
        else:
            Subscription.objects.create(user=user, course=course)
            message = "подписка добавлена"
        return Response({"message": message}, status=status.HTTP_200_OK)
