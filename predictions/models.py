from django.db import models
from django.contrib.auth.models import User

#Create tables requried for predictions in my database

class Prediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    race_id = models.IntegerField(default=0)
    race_round = models.IntegerField(null=True, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True) #Automatically is added when created
    points_earned = models.IntegerField(null=True, blank=True, default=None)
    before_qualifying = models.BooleanField(default=True)

    class Meta:
        unique_together = ('user', 'race_id')

    def __str__(self):
        return f"{self.user.username} Race ID {self.race_id} Round {self.race_round}"


class RacePrediction(models.Model):
    prediction = models.ForeignKey(Prediction, on_delete=models.CASCADE, related_name='race_predictions')
    position = models.IntegerField()
    driver_id = models.CharField(max_length=100) 

    class Meta:
        unique_together = ('prediction', 'position')
        ordering = ['position']

    def __str__(self):
        return f"{self.prediction} P{self.position} Driver ID {self.driver_id}"


class QualifyingPrediction(models.Model):
    prediction = models.ForeignKey(Prediction, on_delete=models.CASCADE, related_name='quali_predictions')
    position = models.IntegerField()
    driver_id = models.CharField(max_length=100) 

    class Meta:
        unique_together = ('prediction', 'position')
        ordering = ['position']

    def __str__(self):
        return f"{self.prediction} Quali P{self.position} Driver ID {self.driver_id}"


class OtherPrediction(models.Model):
    prediction = models.OneToOneField(Prediction, on_delete=models.CASCADE)
    fastest_lap_driver_id = models.CharField(max_length=100, null=True, blank=True) 
    driver_of_the_day_id = models.CharField(max_length=100, null=True, blank=True)
    fastest_pit_stop_time = models.DecimalField(max_digits=10, decimal_places=5, null=True, blank=True)

    def __str__(self):
        return (f"{self.prediction} – FL Driver ID {self.fastest_lap_driver_id}, "
                f"DOTD Driver ID {self.driver_of_the_day_id}, "
                f"Pit {self.fastest_pit_stop_time}s")
