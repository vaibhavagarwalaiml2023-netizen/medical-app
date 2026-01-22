"""
App Configuration for Health Application
"""

from django.apps import AppConfig


class HealthappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'healthapp'
    verbose_name = 'Health Application'
