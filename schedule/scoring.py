from .models import Race, RaceData
from predictions.models import Prediction, RacePrediction, QualifyingPrediction, OtherPrediction
from accounts.models import Account
from datetime import date
from django.db.models import Exists, OuterRef ##This is used to check if a race has occured already
from sigfig import round


#I have seperated the scoring into race, qualifying, and other points
#These all then come together
def calculate_race_points(race, prediction):
    predicted_query = RacePrediction.objects.filter(prediction_id=prediction)
    #Gets all race predicitions

    predicted = {}
    for i in predicted_query:
        predicted[i.position] = i.driver_id
    #Creates dictionary with position and driver

    actual_query = RaceData.objects.using('f1db').filter(race=race.id, type='RACE_RESULT').order_by('position_number')

    actual = {}
    for i in actual_query:
        actual[i.position_number] = i.driver_id
    #Does the same for actual results

    totalpoints = 0

    for pos, driver in predicted.items():
        actualdriver = actual.get(pos)

        if actualdriver is not None:
            if driver == actualdriver:
                totalpoints += 2
            elif (pos + 1 in actual and actual[pos + 1] == driver) or (pos - 1 in actual and actual[pos - 1] == driver):
                totalpoints += 1
    #carries out point logic
    #Returns total points

    return totalpoints

def calculate_quali_points(race, prediction):
    #Same as above but qualifying
    predicted_query = QualifyingPrediction.objects.filter(prediction_id=prediction)

    predicted = {}
    for i in predicted_query:
        predicted[i.position] = i.driver_id

    actual_query = RaceData.objects.using('f1db').filter(race=race.id, type='QUALIFYING_RESULT').order_by('position_number')

    actual = {}
    for i in actual_query:
        actual[i.position_number] = i.driver_id

    totalpoints = 0

    for pos, driver in predicted.items():
        actualdriver = actual.get(pos)

        if actualdriver is not None:
            if driver == actualdriver:
                totalpoints += 1

    return totalpoints

def calculate_other_points(race, prediction):
    totalpoints = 0
    predicted_query = OtherPrediction.objects.get(prediction_id=prediction)

    dotd = RaceData.objects.using('f1db').filter(race_id=race.id, type='DRIVER_OF_THE_DAY_RESULT').order_by('-driver_of_the_day_percentage').first()


    if predicted_query.driver_of_the_day_id == dotd.driver_id:
        totalpoints += 4
    # 1 comparison for dotd

    fastlap = RaceData.objects.using('f1db').filter(race_id=race.id, type='FASTEST_LAP').order_by('fastest_lap_time_millis').first()

    if predicted_query.fastest_lap_driver_id == fastlap.driver_id:
        totalpoints += 5

    # 1 comparison for fastest lap

    pitstop = RaceData.objects.using('f1db').filter(race_id=race.id, type='PIT_STOP').order_by('pit_stop_time_millis').first()

    pit_stop_time = pitstop.pit_stop_time

    if predicted_query.fastest_pit_stop_time:
        pred_pit_stop = predicted_query.fastest_pit_stop_time

        if float(round(pred_pit_stop, sigfigs=5)) == float(round(pit_stop_time, sigfigs=5)):
            totalpoints += 8
        elif float(round(pred_pit_stop, 4)) == float(round(pit_stop_time, 4)):
            totalpoints += 4
        elif float(round(pred_pit_stop, sigfigs=3)) == float(round(pit_stop_time, sigfigs=3)):
            totalpoints += 2
        elif float(round(pred_pit_stop, sigfigs=2)) == float(round(pit_stop_time, sigfigs=2)):
            totalpoints += 1

    #For fastest pitstop points differed in number of significant figures
    #Used significat figures library to compute
    return totalpoints

    
def calculate_all_scores():
    checkexists = RaceData.objects.using('f1db').filter(race=OuterRef('pk'))
    completedraces = Race.objects.using('f1db').filter(year=date.today().year-1).annotate(has_data=Exists(checkexists)).filter(has_data=True)
    completedrace_ids = list(completedraces.values_list('id', flat=True))
    
    unscored_races = Prediction.objects.filter(points_earned=None,  race_id__in=completedrace_ids).order_by('race_id')

    for prediction in unscored_races:
        race = Race.objects.using('f1db').get(id=prediction.race_id)

        total = 0
        total += calculate_race_points(race, prediction)
        total += calculate_other_points(race, prediction)

        if prediction.before_qualifying == 1:
            total = total * 2

        total += calculate_quali_points(race, prediction)
        
        #calls above functions to calculate total points
        prediction.points_earned = total
        prediction.save()
        #Saves in prediction

        account = Account.objects.get(user_id=prediction.user_id)
        account.total_points += total
        account.currency += total
        #Adds to account points total and currency
        account.save()
