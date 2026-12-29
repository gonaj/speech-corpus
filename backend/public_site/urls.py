from django.urls import path

from . import switch, views


app_name = "public_site"

urlpatterns = [
    path("", views.home, name="home"),
    path("guide", views.guide, name="guide"),
    path("faq", views.faq, name="faq"),
    path("licenses", views.licenses, name="licenses"),
    path("licenses/text/<str:filename>", views.license_text, name="license-text"),
    path("language", switch.save_language, name="save-language"),
]
