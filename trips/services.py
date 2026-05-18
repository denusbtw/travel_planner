from django.db import transaction

from trips.exceptions import ProjectCannotBeDeletedError
from trips.models import TravelProject, ProjectPlace


@transaction.atomic
def create_project(data: dict):
    return TravelProject.objects.create(**data)


def delete_project(project: TravelProject):
    has_visited_places = project.places.filter(is_visited=True).exists()

    if has_visited_places:
        raise ProjectCannotBeDeletedError(
            "Project cannot be deleted because it contains visited places"
        )

    project.delete()


@transaction.atomic
def update_project_place(place: ProjectPlace, data: dict):
    if "notes" in data:
        place.notes = data["notes"]

    if "is_visited" in data:
        place.is_visited = data["is_visited"]

    place.save(update_fields=("notes", "is_visited"))

    update_project_completion_status(place.project)

    return place


def update_project_completion_status(project: TravelProject):
    has_places = project.places.exists()
    all_places_visited = has_places and not project.places.filter(
        is_visited=False
    ).exists()

    project.is_completed = all_places_visited
    project.save(update_fields=["is_completed", "updated_at"])
