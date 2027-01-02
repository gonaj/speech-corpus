from django.conf import settings
from django.core import checks

from config.languages import language_configuration_errors


@checks.register()
def check_interface_languages(app_configs, **kwargs):
    problems = language_configuration_errors(
        getattr(settings, "INTERFACE_LANGUAGES", ()),
        settings.LANGUAGE_CODE,
        settings.LANGUAGES,
    )
    return [checks.Error(problem, id="public_site.E001") for problem in problems]
