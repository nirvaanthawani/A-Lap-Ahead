from django.db import models
from django.contrib.auth.models import User
from django_countries.fields import CountryField #As country will be a drop down I have imported Djangos list of countries

TEAM_CHOICES = [
    ('alpine', 'Alpine'),
    ('aston_martin', 'Aston Martin'),
    ('ferrari', 'Ferrari'),
    ('haas', 'Haas'),
    ('kick_sauber', 'Kick Sauber'),
    ('mclaren', 'McLaren'),
    ('mercedes', 'Mercedes'),
    ('racing_bulls', 'Racing Bulls'),
    ('red_bull_racing', 'Red Bull Racing'),
    ('williams', 'Williams'),
]

#As the favourite team choice will be multiple choice I need to create a list with all teams in F1 this will automatically become a dropdown menu by Django

# Defining a new Django Model for an account which will create a new table in the database when I apply migrations

class Account(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='account') #Creates a onetoone relationship between this table and the Django inbuilt table
    country = CountryField()
    fav_team = models.CharField(max_length=40, choices=TEAM_CHOICES, blank=True, null=True)
    #These fields will be filled in by the user on signup

    total_points = models.IntegerField(default=0)
    currency = models.IntegerField(default=0)
    current_item = models.CharField(max_length=100, blank=True, null=True, default='default.png')
    #These will be set to default values upon registration 

    def __str__(self):
        return f"{self.user.username}'s Account"
    #Defined how an object is represented as a string - Used so debugging is easier.