from django.urls import path

from trips.views import TravelProjectListCreateAPIView, TravelProjectDetailAPIView, ProjectPlaceDetailAPIView, \
    ProjectPlaceListCreateAPIView

urlpatterns = [
    path("projects/", TravelProjectListCreateAPIView.as_view(), name="projects_list"),
    path("projects/<int:pk>/", TravelProjectDetailAPIView.as_view(), name="project_detail"),
    path(
        "projects/<int:project_id>/places/",
        ProjectPlaceListCreateAPIView.as_view(),
        name="project_places_list",
    ),
    path(
        "projects/<int:project_id>/places/<int:pk>/",
        ProjectPlaceDetailAPIView.as_view(),
        name="project_place_detail",
    ),
]