from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from schedule.models import Driver


#Creates inventory table
class inventory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    driver_id = models.CharField(max_length=100) 

    class Meta:
        unique_together = ('user', 'driver_id')

    def __str__(self):
        driver = Driver.objects.get(id=self.driver_id)
        return f"{self.user.username} has {driver.name}"