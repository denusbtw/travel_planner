import requests
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import get_object_or_404

from trips.exceptions import (
    ProjectCannotBeDeletedError,
    ProjectPlacesLimitExceededError,
    DuplicateProjectPlaceError,
    PlaceNotFoundInExternalAPIError
)
from trips.models import TravelProject, ProjectPlace


MAX_PLACES_PER_PROJECT = 10
ARTIC_BASE_URL = "https://api.artic.edu/api/v1"


@transaction.atomic
def create_project(data: dict) -> TravelProject:
    external_ids = data.pop("places", [])

    external_places_by_id = fetch_places_by_external_ids(external_ids)

    missing_ids = [
        external_id
        for external_id in external_ids
        if external_id not in external_places_by_id
    ]

    if missing_ids:
        raise PlaceNotFoundInExternalAPIError(
            f"Places with external_ids={missing_ids} were not found."
        )

    project = TravelProject.objects.create(**data)

    project_places = [
        ProjectPlace(
            project=project,
            external_id=external_id,
            title=external_places_by_id[external_id]["title"],
        )
        for external_id in external_ids
    ]

    ProjectPlace.objects.bulk_create(project_places)

    return project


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


@transaction.atomic
def add_place_to_project(project_id: int, data: dict) -> ProjectPlace:
    project = get_object_or_404(TravelProject, id=project_id)

    if project.places.count() >= MAX_PLACES_PER_PROJECT:
        raise ProjectPlacesLimitExceededError(
            "Project cannot contain more than 10 places."
        )

    external_id = data["external_id"]

    place_exists_within_project = project.places.filter(external_id=external_id).exists()
    if place_exists_within_project:
        raise DuplicateProjectPlaceError(
            "This place is already added to the project."
        )

    external_place = fetch_place_by_external_id(external_id)

    if external_place is None:
        raise PlaceNotFoundInExternalAPIError(
            f"Place with external_id={external_id} was not found."
        )

    return ProjectPlace.objects.create(
        project=project,
        external_id=external_place["external_id"],
        title=external_place["title"],
        notes=data.get("notes", ""),
    )


def fetch_place_by_external_id(external_id: int) -> dict | None:
    places = fetch_places_by_external_ids([external_id])
    return places.get(external_id)


def fetch_places_by_external_ids(external_ids: list[int]) -> dict[int, dict]:
    if not external_ids:
        return {}

    places_by_id = {}
    missing_ids = []

    for external_id in external_ids:
        cache_key = f"artic_place:{external_id}"
        cached_place = cache.get(cache_key)

        if cached_place is not None:
            places_by_id[external_id] = cached_place
        else:
            missing_ids.append(external_id)

    if not missing_ids:
        return places_by_id

    response = requests.get(
        f"{ARTIC_BASE_URL}/places",
        params={
            "ids": ",".join(str(external_id) for external_id in missing_ids),
            "fields": "id,title",
        },
        timeout=10,
    )

    response.raise_for_status()

    places_data = response.json().get("data", [])

    for place_data in places_data:
        place = {
            "external_id": place_data["id"],
            "title": place_data.get("title") or "Untitled",
        }

        places_by_id[place["external_id"]] = place

        cache.set(
            f"artic_place:{place['external_id']}",
            place,
            settings.CACHE_TIMEOUT_SECONDS,
        )

    return places_by_id
