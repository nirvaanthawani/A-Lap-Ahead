from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from .forms import UserRegister, UserLogin
from django.contrib.auth.decorators import login_required
from schedule.scoring import calculate_all_scores
from leagues.models import League, League_Junction

def register(request): #Creates the logic for registering
    #If the form was submitted by the user
    if request.method == 'POST': 
        #Create a form and imports it from Django's User Register
        form = UserRegister(request.POST)
        if form.is_valid():
            #Saves the results of the form in a user
            user = form.save()
            global_league = League.objects.get(code="global")
            League_Junction.objects.create(user=user, league=global_league)
            #Adds the user to a global league

            fav_team = form.cleaned_data.get('fav_team')
            league = League.objects.get(code=fav_team)
            League_Junction.objects.create(user=user, league=league)
            #Adds the user to their team league

            country = form.cleaned_data.get('country')
            league = League.objects.get(code=country)
            League_Junction.objects.create(user=user, league=league)
            #Adds the user to their country league
            
            return redirect('login')  
            #Redirects the user to the login page after creating an account
        else:
            #If there are any issues, print the erros
            print(form.errors)
    else: #If the request is GET (just a backup)
        form = UserRegister()
    return render(request, 'accounts/register.html', {'form': form}) #Return and render the HTML page with the form 

def loginuser(request):
    nexturl = request.GET.get('next') or request.POST.get('next') or 'home'
    #If redirected to login page from other source (with @loginrequired return to that page otherwise go to home)
    if request.method == 'POST':
        form = UserLogin(request, data=request.POST)
        if form.is_valid(): #If details are right
            user = form.get_user()
            login(request, user) #Login the user into the website
            return(redirect(nexturl))
    else:
        form = UserLogin() #Backup for get request
    return (render(request, 'accounts/login.html', {'form': form, 'next' : next })) #Render login page

@login_required #checks your logged in before you log out
def logoutuser(request): #Logs the user out
    logout(request)
    return (redirect("home")) #returns home

@login_required
def accountview(request):
    return(render(request, 'accounts/account.html')) #Renders the account details page

