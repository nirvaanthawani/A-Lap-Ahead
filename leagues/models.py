from django.db import models
from django.conf import settings
from django.contrib.auth.models import User


#Each of these represents a table in my database
#Once I create these Classes I use Migrations and Djangos ORM to interact with my database using OOP
class League(models.Model):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, unique=True)
    password = models.CharField(max_length=255, blank=True, null=True) 
    is_private = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_leagues", null=True)
    created_at = models.DateTimeField(auto_now_add=True,null=True)
    iconpath = models.CharField(max_length=255, blank=True, null = True)

    def __str__(self):
        return self.name
    

class League_Junction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name="memberships")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'league')

    def __str__(self):
        return f"{self.user.username} in {self.league.name}"
    
class LeagueMessage(models.Model):
    league = models.ForeignKey(League, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: {self.message[:20]}"
    

class Leaderboard_History(models.Model):
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name="leaderboard_history")
    race_id = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.league.name} - {self.created_at}"
    
class Leaderboard_Save(models.Model):
    history = models.ForeignKey(Leaderboard_History, on_delete=models.CASCADE, related_name="entries")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    points = models.IntegerField(default=0)
    rank = models.IntegerField()

    class Meta:
        ordering = ["rank"]

    def __str__(self):
        return f"{self.user.username} - {self.points} pts (Rank {self.rank})"
