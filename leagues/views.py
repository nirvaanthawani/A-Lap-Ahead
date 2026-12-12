from django.shortcuts import render, get_object_or_404, redirect
from .models import League, League_Junction, LeagueMessage, Leaderboard_History, Leaderboard_Save
from schedule.models import Race, RaceData, Driver
from predictions.models import Prediction, RacePrediction, QualifyingPrediction, OtherPrediction
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Exists, OuterRef
from datetime import date
from random import randint
from sigfig import round as siground

@login_required #Must be logged in for any of the leagues pages
def leagues_page(request):
    public = League.objects.filter(memberships__user=request.user, is_private = 0).order_by('name') #Gets all leagues associated with the user
    private = League.objects.filter(memberships__user=request.user, is_private = 1).order_by('name') #Gets all leagues associated with the user
    leagues = League.objects.filter(is_private=0)
    return render(request, 'leagues.html', {'public': public,
                                            'private': private,
                                            'leagues': leagues})


def latestrace():
    checkexists = RaceData.objects.filter(race=OuterRef('pk'))

    race = (
        Race.objects.using('f1db')
        .filter(year=date.today().year)
        .select_related('grand_prix', 'circuit')
        .annotate(has_data=Exists(checkexists))
        .filter(has_data=True)                   
        .order_by('-date')                 
        .first()   
    )


    if race:
        return(race)
    else:
        race = (
            Race.objects.using('f1db')
            .filter(year=(date.today().year)-1)
            .select_related('grand_prix', 'circuit')
            .annotate(has_data=Exists(checkexists))
            .filter(has_data=True)                   
            .order_by('-date')                 
            .first()   
        )

        if race:
            return (race)
        else:
            return

@login_required 
def league_details(request, league_id): #View function for displaying a league
    league = get_object_or_404(League, id = league_id) #Gets the league based on the league ID in the URL
    #Using or 404 is more secure DoesNotExist error rather than a does not exist
    is_member = League_Junction.objects.filter(league=league, user=request.user).exists()
    if not is_member:
        return(redirect('leagues'))
    #The above checks if the user logged in is part of the league, if not they are redirected to the leageus page

    members = League_Junction.objects.filter(league=league).select_related('user', 'user__account')
    #Gathers a queryset of all members of the league
    #Select Related allows me to use SQL Join access the user and account objects related to the league junction object
    #This allows me to access the other tables without writing an additional query
    leaderboard = []
    for i in members:
        leaderboard.append([i.user.account.total_points, i.user.username, i.joined_at])
    #Places all members in a leaderboard with their total points, username and the time they joined at
            
    leaderboard = sorted(leaderboard, key=lambda x: (-x[0], x[2])) ## Sorts first by number of points but if equal time in league


    #CHAT FEATURE
    #If form sumbitted (posted) ie message sent
    if request.method == 'POST':
        msg = request.POST.get('message', '').strip()
        if msg:
            LeagueMessage.objects.create(league=league, user=request.user, message=msg)
            #Create a new record in the LeagueMessage with the league, user and message
        return(redirect('leaguesdetails', league_id = league.id)) #Refresh the page
    messages = LeagueMessage.objects.filter(league=league).order_by('created_at')
    #Gathers all messages of the specifed league

    admin = False
    if league.created_by == request.user:
        admin = True #Check if currrent user is admin of the league


    #League History Sections
    checkexists = RaceData.objects.filter(race=OuterRef('pk'))
    #Checks the primary key of the outer referece race object that is below
    completedraces = (
        Race.objects.using('f1db')
        .filter(year=(date.today().year)-1) #Current Year
        .select_related('grand_prix', 'circuit')
        .annotate(has_data=Exists(checkexists))
        #Adds a temporary field which checks if there exists a RaceData record with this races primary key
        #Essentially it checks if the race has occurred already as only completed races have data
        .filter(has_data=True) #Only selects races that have occured                  
        .order_by('-date')
        .select_related('grand_prix')                 
    )

    backedupraces = []
    for i in Leaderboard_History.objects.filter(league_id=league_id):
        backedupraces.append(i.race_id)
    #Checks for which races have a leaderboard history record for this league
    #For instance if the league was created after a certain date it wouldn't have a record
    #Stores IDs as because the LeagueHistory is in a different database to the races it cannot access it directly

    races = []
    for i in completedraces:
        if i.id in backedupraces:
            races.append(i)
    #Gets the race object for all backed up races
    #This is for a list of all races that we should be able to see league history

    #League Progression Graph

    xvalues = []
    membersdict = {}    

    for i in range(len(completedraces)-1, -1, -1):
        xvalues.append(completedraces[i].grand_prix.name)
    #X Values are just the names of all completed races
    #Y Axis was hard to implement
    # For each race I needed each members points in the league
    
    for i in members: #I iterated through members
        racesdict = {}

        for j in completedraces: # I then iterated through races
            history = Leaderboard_History.objects.filter(league=league, race_id=j.id).first()
            # I got the leaderboard history record of this league and race
            racesdict[j.grand_prix.name] = None
            #Create a item in the dictionary with currently the key as the race name and default value as None
            raceid = j.id
            save = Leaderboard_Save.objects.filter(history=history, user_id=i.user.id).first()
            #Tries to get a Leaderboard Saev record of the race for that league for the user
            #If it exists it overrides None to the points
            if save:
                racesdict[j.grand_prix.name] = save.points
            #This creates a dictionary with each race in the year and if the user was in the league duirng the race, their total points at that time

        membersdict[i.user.username] = racesdict
        #This dictionary is then appended to the members dictionary
        #So the dictionary could be like follows
        # {
        #   "user1": {"Race1": 12, "Race2": 10, ...},
        #   "user2": {"Race1": None, "Race2": 7, ...},
        #   ...
        # }
        #In the javascript when then creating the graph, each user will be a new line 
        #And each points value for each race will be a y value

        


    return render(request, 'leaguedetails.html', {'league':league,
                                                  'leaderboard':leaderboard,
                                                  'messages':messages,
                                                  'admin':admin,
                                                  'races': races,
                                                  'xvalues': xvalues,
                                                  'yvalues': membersdict})

def generate_league_code():
    while True:
        code = str(randint(0,999999))
        if len(League.objects.filter(code=code))== 0:
            return code
        
def create_league(request): 
    #On the league page there is a form to create a league
    if 'create_league' in request.POST:
        name= request.POST.get('create_name')
        password = request.POST.get('create_password')
        league = League.objects.create(name=name, code=generate_league_code(), password=password, is_private=True, created_by_id=request.user.id)
        #Create the league
        League_Junction.objects.create(league_id=league.id, user_id=request.user.id)
        #Add the creator to the league
        return redirect('leaguesdetails', league_id=league.id)
        #Take them to the league
    return redirect('leagues')
    #Otherwise just reload the page ie do nothing

def join_league(request):
    #Similar to above
    if 'join_league' in request.POST:
        code = request.POST.get('join_code')
        password = request.POST.get('join_password')
        #As double verification both the league code and the league password are required to join the league
        #Prevents guessing either or
        try:
            league = League.objects.get(code=code, password=password)
            #First try to find a league with the code and password provided
            try:
                #Ensure they arent a member already
                League_Junction.objects.get(league_id=league.id, user_id=request.user.id)
                messages.error(request, 'You Are Already A Member')
                return redirect('leagues')
            except League_Junction.DoesNotExist:
                #If they arent a member, add them by creating a record in the table
                League_Junction.objects.create(league_id=league.id, user_id=request.user.id)
                return redirect('leaguesdetails', league_id=league.id)
                #Take them to the league
        except League.DoesNotExist:
            #If the league doesnt exist return error message
            messages.error(request, 'Incorrect Code or Password')
            return redirect('leagues')
    return redirect('leagues')
        
def league_admin(request, league_id):
    league = League.objects.get(id = league_id)
    #Get league object
    if league.created_by == request.user:
        members = League_Junction.objects.filter(league=league).select_related('user')
    #If the user logged in is the creator/admin of the league
        if request.method == "POST":
            #Lets the admin change the name or password of the league
            if 'change_name' in request.POST:
                new_name = request.POST.get('name')
                print(new_name)
                if new_name:
                    league.name = new_name
                    league.save()
            elif 'change_password' in request.POST:
                new_password = request.POST.get('password')
                if new_password:
                    league.password = new_password
                    league.save()

        return render(request, 'leagueadmin.html', {'league':league,
                                                    'members': members})
    return redirect('leagues')   
    #Else redirect to the leagues pages

def delete_user(request, league_id, user_id): 
    league = League.objects.get(id = league_id)
    if league.created_by == request.user and user_id!= request.user.id:
        #If logged in user is the admin then it deletes the user
        try:
            League_Junction.objects.get(league_id=league_id, user_id=user_id).delete()
        except League_Junction.DoesNotExist:
            pass
        return redirect('leagueadmin', league_id=league.id)
        
    return redirect('leagues')  

def transfer_admin(request, league_id, user_id):
    #Similar as above but allows the user to transfer admin status
    league = League.objects.get(id = league_id)
    if league.created_by == request.user and user_id != request.user.id:
        new_admin = User.objects.get(id=user_id)
        league.created_by = new_admin
        league.save()
        return redirect('leaguesdetails', league_id=league.id)  
    return redirect('leagues')  

def delete_league(request, league_id):
    #Again similar as above but can delete the entire league
    #As well as all related records
    league = League.objects.get(id = league_id)
    if league.created_by == request.user:
        Leaderboard_Save.objects.filter(history__league=league).delete()
        Leaderboard_History.objects.filter(league=league).delete()
        LeagueMessage.objects.filter(league=league).delete()
        League_Junction.objects.filter(league_id = league_id).delete()
        league.delete()
        return redirect('leagues')  
    return redirect('leagues')  


#The below function is what creates the league history and league save records
#It is run everytime the database is updated i.e. after each race
#It is called in the schedule app
def backupleague():
    all_leagues = League.objects.all()
    checkexists = RaceData.objects.filter(race=OuterRef('pk'))

    race = (
        Race.objects.using('f1db')
        .filter(year=date.today().year-1)
        .select_related('grand_prix', 'circuit')
        .annotate(has_data=Exists(checkexists))
        .filter(has_data=True)                   
        .order_by('-date')                 
        .first()   
    )

    #Gets the most recent race that has completed as this would not have a existing backup
    if not race:
        return 
    else:
        race_id = race.id

    for league in all_leagues:
        
        #For each league
        members = League_Junction.objects.filter(league=league).select_related('user', 'user__account')
        #Get all members
        leaderboard = []
        for i in members:
            leaderboard.append([i.user.account.total_points, i.user, i.joined_at])
                
        leaderboard = sorted(leaderboard, key=lambda x: (-x[0], x[2])) ## Sorts first by number of points but if equal time in league
        #Same logic as within the league to create a leaderboard

        history, is_created = Leaderboard_History.objects.get_or_create(league=league, race_id=race_id)
        #Get or create will set is_created to true if it created it or viseversa

        if is_created:
            #This means if it has just been created then create all the individual saves for
            #each user in the specific league
            for i, j in enumerate(leaderboard, start=1):
                Leaderboard_Save.objects.create(
                    history=history,
                    user=j[1],
                    points=j[0],
                    rank=i
                )
        #This repeats for all leagues and essentially saved the 

def leaguehistory(request, league_id, race_id):
    #Gets all the league history for a specific league and race
    league = League.objects.get(id=league_id)
    race = Race.objects.using('f1db').filter(id=race_id).select_related('grand_prix').first()

    history = Leaderboard_History.objects.get(league_id=league_id, race_id=race_id)
    saves = Leaderboard_Save.objects.filter(history=history).select_related('user')
    

    return render(request, 'league_history.html', {'league':league,
                                                   'race': race,
                                                   'history':saves})

def otherspredictions(request, user_id, race_id):
    #This allows you to see others past predictions and points for a past race
    race = Race.objects.using('f1db').filter(id=race_id).first()
    user= User.objects.get(id=user_id)
    #The logic is very similar to that used in the predictions app for your own predictions
    #Refer there for details
    results = RaceData.objects.using('f1db').filter(race_id = race.id, type='RACE_RESULT')
    resultslist = []
    for i in results:
        resultslist.append((Driver.objects.using('f1db').get(id=i.driver_id), i.position_text))

    qualiresults = RaceData.objects.using('f1db').filter(race_id = race.id, type='QUALIFYING_RESULT')
    qualiresultslist = []
    for i in qualiresults:
        qualiresultslist.append((Driver.objects.using('f1db').get(id=i.driver_id), i.position_text))

    otherresults ={
    'dotd' : RaceData.objects.using('f1db').filter(race_id=race.id, type='DRIVER_OF_THE_DAY_RESULT').order_by('-driver_of_the_day_percentage').select_related('driver').first(),
    'fastestlap' : RaceData.objects.using('f1db').filter(race_id=race.id, type='FASTEST_LAP').order_by('fastest_lap_time_millis').select_related('driver').first(),
    'pitstop' : RaceData.objects.using('f1db').filter(race_id=race.id, type='PIT_STOP').order_by('pit_stop_time_millis').select_related('driver').first(),
    }
    
    prediction = Prediction.objects.filter(race_id=race.id, user=user).first()
    if not prediction:
        return render(request, 'otherspredictions.html', {
            'race': race,
            'data': None,
            'results': resultslist,
            'qualiresults': qualiresultslist,
            'otherresults': otherresults,
            'user': user,
        })
    
    race_positions = RacePrediction.objects.filter(prediction=prediction).order_by('position')
    quali_positions = QualifyingPrediction.objects.filter(prediction=prediction).order_by('position')
    other = OtherPrediction.objects.filter(prediction=prediction).first()

    raceobjects =[]
    qualiobjects = []
    otherobjects = {
        'fastestlap': [None,0],
        'dotd': [None,0],
        'pitstop':[None,0],
    }

    for i in race_positions:
        raceobjects.append((Driver.objects.using('f1db').filter(id=i.driver_id), i.position))
    for i in quali_positions:
        qualiobjects.append((Driver.objects.using('f1db').filter(id=i.driver_id), i.position))
    
    points = []

    for j,i in enumerate(raceobjects):
        if i[0][0] == resultslist[j][0] and resultslist[j][1] != 'DNF':
            points.append(2)
        elif j>=0 and j<=len(raceobjects)-2:
            if i[0][0] == resultslist[j-1][0] or i[0][0] == resultslist[j+1][0]:
                points.append(1)
            else:
                points.append(0)
        else:
            points.append(0)

    qualipoints = []

    for j,i in enumerate(qualiobjects):
        if i[0][0] == qualiresultslist[j][0] and qualiresultslist[j][1] != 'NC':
            qualipoints.append(1)
        else:
            qualipoints.append(0)

    if other:
        if other.fastest_lap_driver_id:
            driver_fl = Driver.objects.using('f1db').filter(id=other.fastest_lap_driver_id).first()
            if driver_fl:
                otherobjects['fastestlap'][0] = (driver_fl)
                if otherresults['fastestlap'].driver_id == driver_fl.id:
                    otherobjects['fastestlap'][1] = 5
        if other.driver_of_the_day_id:
            driver_dotd = Driver.objects.using('f1db').filter(id=other.driver_of_the_day_id).first()
            if driver_dotd:
                otherobjects['dotd'][0] = driver_dotd
                if otherresults['dotd'].driver_id == driver_dotd.id:
                    otherobjects['dotd'][1] = 4

    if other.fastest_pit_stop_time != None:
        otherobjects['pitstop'][0] = (other.fastest_pit_stop_time)

        if float(siground(other.fastest_pit_stop_time, sigfigs=5)) == float(siground(otherresults['pitstop'].pit_stop_time, sigfigs=5)):
            otherobjects['pitstop'][1] = 8
        elif float(siground(other.fastest_pit_stop_time, 4)) == float(siground(otherresults['pitstop'].pit_stop_time, 4)):
            otherobjects['pitstop'][1]= 4
        elif float(siground(other.fastest_pit_stop_time, sigfigs=3)) == float(siground(otherresults['pitstop'].pit_stop_time, sigfigs=3)):
            otherobjects['pitstop'][1] = 2
        elif float(siground(other.fastest_pit_stop_time, sigfigs=2)) == float(siground(otherresults['pitstop'].pit_stop_time, sigfigs=2)):
            otherobjects['pitstop'][1] = 1

    


    racepreandpoints = list(zip(raceobjects, points))
    qualipreandpoints = list(zip(qualiobjects, qualipoints))

    data = {
        'race_positions': racepreandpoints,
        'quali_positions': qualipreandpoints,
        'other': otherobjects,
        'before_qualifying': prediction.before_qualifying,
        'total_points': prediction.points_earned
    }


    return render(request, 'otherspredictions.html', {
        'race': race,
        'data': data,
        'results': resultslist,
        'qualiresults': qualiresultslist,
        'otherresults' : otherresults,
        'user': user,
    })


