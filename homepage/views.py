from django.shortcuts import render
from schedule.models import Race, RaceData
from leagues.views import latestrace
from accounts.models import Account

def view_home(request): #View that renders the home page
    if request.user.is_authenticated:
        account = Account.objects.get(user= request.user)
        points = account.total_points
        #Gathers users points if logged in
        lastrace = latestrace()
        #Calls latest race function from leagues.views

        lastracewinners = []
        lastracedata = RaceData.objects.using('f1db').filter(race=lastrace, type='RACE_RESULT').exclude(position_number=None).order_by('position_number').select_related('driver', 'race__grand_prix')
        #Returns a query set of the Race Position of the last race
        for i in range(5):
            lastracewinners.append(lastracedata[i])
        #Stores the top 5
            
        nextrace = Race.objects.using('f1db').filter(id=(lastrace.id+1)).select_related('grand_prix__country').first()
        #Gets the next race by adding 1 to the race id of the last race

        nextraceflag = f'flags/{(nextrace.grand_prix.country.alpha2_code).lower()}.png'
        #Stores the file path of the flag of the next race
        return render(request, 'index.html', { #Returns the page returning the data
            'points': points,
            'lastrace':lastracewinners,
            'nextrace':nextrace,
            'nextraceflag':nextraceflag,
            'authenticated': True})
    else:
        #If the user is not logged in does not show account specific details
        lastrace = latestrace()
        
        lastracewinners = []
        lastracedata = RaceData.objects.using('f1db').filter(race=lastrace, type='RACE_RESULT').exclude(position_number=None).order_by('position_number').select_related('driver','race__grand_prix')
        for i in range(5):
            lastracewinners.append(lastracedata[i])
            
        nextrace = Race.objects.using('f1db').filter(id=(lastrace.id+1)).select_related('grand_prix__country').first()
        nextraceflag = f'flags/{(nextrace.grand_prix.country.alpha2_code).lower()}.png'
        return render(request, 'index.html', {
            'lastrace':lastracewinners,
            'nextrace':nextrace,
            'nextraceflag':nextraceflag,
            'authenticated': False,})



#Function to display a custom error 404 page
def custom_404(request, path=None):
    return(render(request, '404.html', status=404))