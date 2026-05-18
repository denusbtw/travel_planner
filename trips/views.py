from django.db.models import Count
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from .models import TravelProject, ProjectPlace
from .serializers import (
    TravelProjectCreateSerializer,
    TravelProjectListSerializer,
    TravelProjectUpdateSerializer,
    TravelProjectDetailSerializer,
    ProjectPlaceReadSerializer, ProjectPlaceCreateSerializer, ProjectPlaceUpdateSerializer,
)
from .services import delete_project, create_project, update_project_place, add_place_to_project
from .exceptions import (
    ProjectCannotBeDeletedError,
    PlaceNotFoundInExternalAPIError,
    ProjectPlacesLimitExceededError,
    DuplicateProjectPlaceError
)


class TravelProjectListCreateAPIView(generics.ListCreateAPIView):
    queryset = (
        TravelProject.objects.
        prefetch_related("places")
        .annotate(places_count=Count("places"))
    )
    filterset_fields = ["is_completed", "start_date"]
    search_fields = ["name", "description"]
    ordering_fields = ["start_date", "created_at", "updated_at", "places_count"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return TravelProjectCreateSerializer
        return TravelProjectListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        project = create_project(serializer.validated_data)

        response_serializer = TravelProjectDetailSerializer(project)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class TravelProjectDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TravelProject.objects.prefetch_related("places").all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return TravelProjectUpdateSerializer
        return TravelProjectDetailSerializer

    def perform_destroy(self, instance):
        try:
            delete_project(instance)
        except ProjectCannotBeDeletedError as error:
            raise ValidationError({"detail": str(error)})


class ProjectPlaceListCreateAPIView(generics.ListCreateAPIView):
    filterset_fields = ["is_visited", "external_id"]
    search_fields = ["title", "notes"]
    ordering_fields = ["created_at", "updated_at", "title"]
    ordering = ["created_at"]

    def get_queryset(self):
        return ProjectPlace.objects.filter(project_id=self.kwargs["project_id"])

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProjectPlaceCreateSerializer
        return ProjectPlaceReadSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            place = add_place_to_project(
                project_id=self.kwargs["project_id"],
                data=serializer.validated_data,
            )
        except (
                PlaceNotFoundInExternalAPIError,
                ProjectPlacesLimitExceededError,
                DuplicateProjectPlaceError,
        ) as error:
            raise ValidationError({"detail": str(error)})

        response_serializer = ProjectPlaceReadSerializer(place)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class ProjectPlaceDetailAPIView(generics.RetrieveUpdateAPIView):
    def get_queryset(self):
        return ProjectPlace.objects.filter(project_id=self.kwargs["project_id"])

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return ProjectPlaceUpdateSerializer
        return ProjectPlaceReadSerializer

    def perform_update(self, serializer):
        update_project_place(place=serializer.instance, data=serializer.validated_data)
