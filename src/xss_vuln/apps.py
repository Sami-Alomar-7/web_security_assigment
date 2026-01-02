from django.apps import AppConfig

class XssVulnConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'xss_vuln'
