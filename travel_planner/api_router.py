from django.urls import path

from trips.views import TravelProjectListCreateAPIView, TravelProjectDetailAPIView

urlpatterns = [
    path("projects/", TravelProjectListCreateAPIView.as_view(), name="projects_list"),
    path("projects/<int:pk>/", TravelProjectDetailAPIView.as_view(), name="project_detail"),
]