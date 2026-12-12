from django import forms  #Imports Django's Form Handler
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm #Built in forms for user signup and signin
from django.contrib.auth.models import User
from django_countries.widgets import CountrySelectWidget #in built drop down menu for all countries
from django_countries.fields import CountryField
from .models import Account, TEAM_CHOICES #My custom models



class UserRegister(UserCreationForm):  ###Inherits from Django's User creation form
    email = forms.EmailField(required=True)
    country = CountryField().formfield(widget=CountrySelectWidget())
    fav_team = forms.ChoiceField(choices=TEAM_CHOICES, required=False)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email
        ##Ensures no duplicate emails

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'country', 'fav_team']

    #The Meta class is used to edit the user model with the details as requried and this is created by Django
    

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit == True:  #Checks everything is valid first
            user.save()
            Account.objects.create(
                user=user,
                country=self.cleaned_data['country'],
                fav_team=self.cleaned_data['fav_team']
            )
        return user
    
    ##Override the save method so that it is saved to User table but also a one to one link is created with the account
    #This has to be done as I cannot add fields like country to the djnago table but it should be linked to the user

class UserLogin(AuthenticationForm):
    username = forms.CharField(label='Username')
    password = forms.CharField(widget=forms.PasswordInput, label='Password') #Makes dots appear rather than text

