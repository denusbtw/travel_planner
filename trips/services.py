from django.db import transaction

from trips.exceptions import ProjectCannotBeDeletedError
from trips.models import TravelProject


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
