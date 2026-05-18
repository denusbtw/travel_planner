import requests
from django.conf import settings
from django.core.cache import cache


class ArticClient:

    def __init__(self, base_url):
        self.base_url = base_url

    def fetch_place_by_external_id(self, external_id: int) -> dict | None:
        places = self.fetch_places_by_external_ids([external_id])
        return places.get(external_id)

    def fetch_places_by_external_ids(self, external_ids: list[int]) -> dict[int, dict]:
        if not external_ids:
            return {}

        places_by_id = {}
        missing_ids = []

        for external_id in external_ids:
            cached_place = self._get_cached_place(external_id)

            if cached_place is not None:
                places_by_id[external_id] = cached_place
            else:
                missing_ids.append(external_id)

        if not missing_ids:
            return places_by_id

        fetched_places = self._fetch_places_from_api(missing_ids)

        for place in fetched_places:
            places_by_id[place["external_id"]] = place
            self._cache_place(place)

        return places_by_id

    def _fetch_places_from_api(self, external_ids: list[int]) -> list[dict]:
        response = requests.get(
            f"{self.base_url}/places",
            params={
                "ids": ",".join(str(external_id) for external_id in external_ids),
                "fields": "id,title",
            },
            timeout=10,
        )
        response.raise_for_status()

        places_data = response.json().get("data", [])

        return [
            {
                "external_id": place_data["id"],
                "title": place_data.get("title") or "Untitled",
            }
            for place_data in places_data
        ]

    def _get_cached_place(self, external_id: int) -> dict | None:
        return cache.get(self._get_place_cache_key(external_id))

    def _cache_place(self, place: dict) -> None:
        cache.set(
            self._get_place_cache_key(place["external_id"]),
            place,
            settings.CACHE_TIMEOUT_SECONDS,
        )

    def _get_place_cache_key(self, external_id: int) -> str:
        return f"artic_place:{external_id}"
