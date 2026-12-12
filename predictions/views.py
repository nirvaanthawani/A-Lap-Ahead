from django.shortcuts import render, get_object_or_404, redirect
from .models import Prediction, RacePrediction, OtherPrediction, QualifyingPrediction
from schedule.models import Driver, Race, RaceData
from django.contrib.auth.decorators import login_required
from django.utils.timezone import now, make_aware
import datetime
from sigfig import round as siground



@login_required  #A user msut be logged in to submit predictions
def make_prediction(request, year, round):
    race = get_object_or_404(Race.objects.using('f1db'), year__year=year, round=round) #Learned that this function prevents 500 internal server errors whcih could get messy
    year_value = race.year.year

    drivers = Driver.objects.using('f1db').filter(
        seasonentrantdriver__year__year=year_value,
        seasonentrantdriver__test_driver=0
    ).distinct().order_by('full_name')

    #Gets all drivers in the selected race

    #Need to check if it was submitted before qualifying
    qualifying_date = race.qualifying_date
    qualifying_time = race.qualifying_time
    qualifying_dateandtime = make_aware(datetime.datetime.strptime(f"{qualifying_date} {qualifying_time[:5]}", "%Y-%m-%d %H:%M"), timezone=datetime.timezone.utc)
    #Need to first convert to standard format for date and time and make Djnago aware that it is a UTC time. this will then be handled for local timezones automatically
    
    #CHANGE FOR TESTING
    # simulated_now = make_aware(
    #     datetime.datetime(2025, 11, 9, 12, 0),
    #     timezone=datetime.timezone.utc
    # )

    # beforequalifying = simulated_now < qualifying_dateandtime
    #ENDOFCHANGE


    beforequalifying = now() < qualifying_dateandtime
    
    if request.method == 'POST':
        prediction, _ = Prediction.objects.get_or_create(user=request.user, race_id=race.id)
        
        prediction.before_qualifying = beforequalifying
        prediction.save()
         

        # Save race predictions
        RacePrediction.objects.filter(prediction=prediction).delete()
        for i in range(1, 16):
            driver_id = request.POST.get(f'position_{i}')
            if driver_id:
                RacePrediction.objects.create(prediction=prediction, position=i, driver_id=(driver_id))

        if beforequalifying == True:
            # Save quali predictions
            QualifyingPrediction.objects.filter(prediction=prediction).delete()
            for i in range(1, 6):
                driver_id = request.POST.get(f'quali_position_{i}')
                if driver_id:
                    QualifyingPrediction.objects.create(prediction=prediction, position=i, driver_id=(driver_id))

        # Save other predictions
        fastest_lap_id = request.POST.get('fastest_lap')
        driver_of_the_day_id = request.POST.get('driver_of_the_day')
        fastest_pit_stop_time = request.POST.get('fastest_pit_stop_time')

        other_pred, _ = OtherPrediction.objects.get_or_create(prediction=prediction)
        other_pred.fastest_lap_driver_id = fastest_lap_id or None
        other_pred.driver_of_the_day_id = driver_of_the_day_id or None
        other_pred.fastest_pit_stop_time = fastest_pit_stop_time or None
        other_pred.save()

        return redirect('schedule')
    

    return render(request, 'make_predictions.html', {
        'race': race,
        'drivers': drivers,
        'finisher_positions': range(1, 16),
        'quali_positions': range(1, 6),
        'beforequali' : beforequalifying
    })

@login_required
def see_prediction(request, year, round):
    #This is in the case that you have made a prediction for a race but it has not occured yet
    race = get_object_or_404(Race.objects.using('f1db'), year__year=year, round=round)
    prediction = Prediction.objects.filter(race_id=race.id, user=request.user).first()
    if not prediction:
        #If prediction doesnt exist return nothing
        return render(request, 'see_predictions.html', {
            'race': race,
            'data': None,
        })
    
    race_positions = RacePrediction.objects.filter(prediction=prediction).order_by('position')
    quali_positions = QualifyingPrediction.objects.filter(prediction=prediction).order_by('position')
    other = OtherPrediction.objects.filter(prediction=prediction).first()

    #Otherwise gather the predictions for the user
    raceobjects =[]
    qualiobjects = []
    otherobjects = {
        'fastestlap': None,
        'dotd': None,
        'pitstop':None,
    }

    for i in race_positions:
        raceobjects.append((Driver.objects.using('f1db').filter(id=i.driver_id), i.position))
    for i in quali_positions:
        qualiobjects.append((Driver.objects.using('f1db').filter(id=i.driver_id), i.position))
    
    #As my predictions are in a seperate database to the F1 data I have to gather the objects using the id

    if other:
        if other.fastest_lap_driver_id:
            driver_fl = Driver.objects.using('f1db').filter(id=other.fastest_lap_driver_id).first()
            if driver_fl:
                otherobjects['fastestlap'] = (driver_fl)
        if other.driver_of_the_day_id:
            driver_dotd = Driver.objects.using('f1db').filter(id=other.driver_of_the_day_id).first()
            if driver_dotd:
                otherobjects['dotd'] = driver_dotd
    #Also gets objects for the other predictions
    otherobjects['pitstop'] = (other.fastest_pit_stop_time)

    data = {
        'race_positions': raceobjects,
        'quali_positions': qualiobjects,
        'other': otherobjects,
        'before_qualifying': prediction.before_qualifying
    }

    return render(request, 'see_predictions.html', {
        'race': race,
        'data': data
    })
    #Returns all the data and renders page


@login_required
def see_past_prediction(request, year, round):
    #This is for predictions that are in the past and so race data is available
    #as well as points
    race = get_object_or_404(Race.objects.using('f1db'), year__year=year, round=round)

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
    
    #The above uses F1DB to get the actual results of the race
    prediction = Prediction.objects.filter(race_id=race.id, user=request.user).first()
    if not prediction:
        #if no prediction was made then only the actual results are returned and the page is rendered
        return render(request, 'see_past_predictions.html', {
            'race': race,
            'data': None,
            'results': resultslist,
            'qualiresults': qualiresultslist,
            'otherresults': otherresults,
        })
    
    #if a prediction is made gather them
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
    
    
    #The below checks the predictions against the results to calculate points
    #these points are displaced next to each predicition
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

    #The python siground function from the sigfig library rounds to sigfigs
    #This achieves the points calculations for pitstops as described in the design section
    


    racepreandpoints = list(zip(raceobjects, points))
    qualipreandpoints = list(zip(qualiobjects, qualipoints))
    #Returns the driver and the points together

    data = {
        'race_positions': racepreandpoints,
        'quali_positions': qualipreandpoints,
        'other': otherobjects,
        'before_qualifying': prediction.before_qualifying,
        'total_points': prediction.points_earned
    }
    #Collecting all data in a dictionary before passing it through

    return render(request, 'see_past_predictions.html', {
        'race': race,
        'data': data,
        'results': resultslist,
        'qualiresults': qualiresultslist,
        'otherresults' : otherresults,
    })


