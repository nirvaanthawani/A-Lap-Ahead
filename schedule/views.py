from django.shortcuts import render
from .models import Race, RaceData
from predictions.models import Prediction
from datetime import date
from django.db.models import Exists, OuterRef ##This is used to check if a race has occured already

def displayschedule(request):
    checkexists = RaceData.objects.filter(race=OuterRef('pk'))
    races = Race.objects.using('f1db').filter(year=date.today().year).select_related('grand_prix', 'circuit').annotate(has_data=Exists(checkexists))
    #Returns all races of this year
    #with a tag if it has finished
    predicteddata = []
    if request.user.is_authenticated:
        for i in races:
            prediction = Prediction.objects.filter(race_id=i.id, user=request.user).first()
            if prediction:
                predicteddata.append(i.id)
    #Also if the race has been predicted or not

        
    return render(request, 'schedule.html', {'races': races, 'predicted':predicteddata})

