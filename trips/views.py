from django.db.models import Count
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import TravelProject
from .serializers import (
    TravelProjectCreateSerializer,
    TravelProjectListSerializer,
    TravelProjectUpdateSerializer,
    TravelProjectDetailSerializer
)
from .services import delete_project, create_project
from .exceptions import ProjectCannotBeDeletedError


class TravelProjectListCreateAPIView(generics.ListCreateAPIView):
    queryset = (
        TravelProject.objects.
        prefetch_related("places")
        .annotate(places_count=Count("places"))
    )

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
