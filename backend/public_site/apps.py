from django.apps import AppConfig


class PublicSiteConfig(AppConfig):
    name = "public_site"

    def ready(self):
        from . import checks  # noqa: F401  (registers system checks)
