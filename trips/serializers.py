from rest_framework import serializers
from .models import TravelProject, ProjectPlace


class ProjectPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = (
            "id",
            "external_id",
            "title",
            "notes",
            "is_visited",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("title", "external_id")


class TravelProjectListSerializer(serializers.ModelSerializer):
    places_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = TravelProject
        fields = (
            "id",
            "name",
            "description",
            "start_date",
            "is_completed",
            "places_count",
            "created_at",
            "updated_at"
        )


class TravelProjectDetailSerializer(serializers.ModelSerializer):
    places = ProjectPlaceSerializer(many=True, read_only=True)

    class Meta:
        model = TravelProject
        fields = (
            "id",
            "name",
            "description",
            "start_date",
            "is_completed",
            "places",
            "created_at",
            "updated_at"
        )


class TravelProjectCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    start_date = serializers.DateField(required=False, allow_null=True)


class TravelProjectUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TravelProject
        fields = (
            "name",
            "description",
            "start_date",
        )


class ProjectPlaceCreateSerializer(serializers.Serializer):
    external_id = serializers.IntegerField()


class ProjectPlaceReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ("id", "external_id", "title", "notes", "is_visited", "created_at", "updated_at")


class ProjectPlaceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectPlace
        fields = ("notes", "is_visited")
