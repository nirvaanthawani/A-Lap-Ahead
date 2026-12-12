from django.apps import AppConfig
import os
from . import scheduler


# When Django normally run it starts 2 processes
# This was making my schedule function start twice
# This ensures that this app only starts once so that only 1 schedule function is working

class ScheduleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'schedule'

    def ready(self):
        if os.environ.get('RUN_MAIN') != 'true':
            return 
        scheduler.start()