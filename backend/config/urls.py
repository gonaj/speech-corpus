from django.urls import include, path


urlpatterns = [
    path("", include("public_site.urls")),
]
