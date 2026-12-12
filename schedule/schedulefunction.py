from django.shortcuts import render
from django.http import HttpResponse
from .models import Race

import requests
import os
import zipfile


#These are the two functions that I require to run on a schedule
#Here I have just coded the functions
#The scheduling is handled in scheduler.py

def updatedb():
    #After every race the database updates
    #I needed to create a function that downloads the new database from GitHub
    pathtodb = r"C:\Users\nirva\A Lap Ahead\f1db.db"
    temporarypath = 'temporary.zip'
    file = r'C:\Users\nirva\A Lap Ahead\schedule\currentversion.txt'

    release = requests.get('https://api.github.com/repos/f1db/f1db/releases/latest')
    #Gets the latest release of the GitHub Rest API endpoint using the requests library
    data = release.json()
    #Translates it into djson
    version = data['tag_name']
    #Gets the version number

    with open(file, 'r') as f:
        current = f.read().strip()
    #Checks for the current stored version in my folder
    
    if current == version:
        return None

    #If they are equal then then no update has been made so it returns nothing and breaks out of the function
    #Otherwise it finds the url that downloads the newest version of the sqlite version of the database
    
    for i in data['assets']:
        if i['name'] == 'f1db-sqlite.zip':
            downloadurl = i['browser_download_url']
            break
    

    response = requests.get(downloadurl)
    #Downloads the file and stores it in a temporary folder
    with open(temporarypath, 'wb') as f:
        f.write(response.content)


    zipFile = zipfile.ZipFile(temporarypath, 'r')

    zipFile.extract('f1db.db', path=os.path.dirname(pathtodb))
    #Unzips the context and extracts the f1db.db file and this replaces the database in my project
    #Therefore updating the database
    zipFile.close()

    with open(file, 'w') as f:
        f.write(version)
    #Updates the current version in my project

    os.remove(temporarypath)
    #removes the temporary path folder


    from .scoring import calculate_all_scores
    calculate_all_scores()
    #Calls the function from scoring.py to calculate all scores
    #As the database is just updated, it now needs to compare the latest predictions to the latest outcomes
    
    from leagues.views import backupleague
    #Calls the backup league function to store the current leaderboard for all leagues
    backupleague()
    print('Update Complete')

    return None


def emailreminder():
    #This sends emails to remind people tp sumbit predictions
    from leagues.views import latestrace
    from datetime import datetime, timedelta, date
    from django.core.mail import send_mail
    from django.conf import settings
    from django.contrib.auth.models import User

    simulated_today = date(2026, 3, 5)

    #gets the next race object using the latest race function from leagues.views
    nextrace = Race.objects.using('f1db').get(id=(latestrace().id+1))
    day = simulated_today.weekday()
    #Gets todays day
    #If its a tuesday it rewrites a file to hold 0.
    #This implies a reminder email has not been sent
    if day == 1:
        with open("reminder.txt", "w") as reminder:
            reminder.write('0')


    with open('reminder.txt', 'r') as reminder:
        sent = int(reminder.read())

    
    nextracetime = nextrace.free_practice_1_date 
    #Then if it is 1 day before the next race
    #It sends the following email to all users

    if (simulated_today == nextracetime - timedelta(days=1) and sent==0):
        users = User.objects.all()
        emails = []
        for i in users:
            emails.append(i.email)

        subject = "Don't forget to submit predictions for the upcoming GP"
        message = "Remember to sumbit your predictions before qualifying to earn double points and beat all your friends if you haven't already!!"
        from_email =  settings.EMAIL_HOST_USER
        to_emails = emails
        for i in to_emails:
            send_mail(subject, message, from_email, [i])

        with open("reminder.txt", "w") as reminder:
            reminder.write('1')
        #it then stores 1 to indicate that the reminder email has already been sent and should not be sent again
        #Until it is reset again on a Tuesday and then 1 day before the next race
        print('email sent')
    print('done')
    return




# def emailreminder():
#     #This sends emails to remind people tp sumbit predictions
#     from leagues.views import latestrace
#     from datetime import datetime, timedelta, date
#     from django.core.mail import send_mail
#     from django.conf import settings
#     from django.contrib.auth.models import User

#     #gets the next race object using the latest race function from leagues.views
#     nextrace = Race.objects.using('f1db').get(id=(latestrace().id+1))
#     day = date.today().weekday()
#     #Gets todays day
#     #If its a tuesday it rewrites a file to hold 0.
#     #This implies a reminder email has not been sent
#     if day == 1:
#         with open("reminder.txt", "w") as reminder:
#             reminder.write('0')


#     with open('reminder.txt', 'r') as reminder:
#         sent = int(reminder.read())

    
#     nextracetime = nextrace.free_practice_1_date 
#     #Then if it is 1 day before the next race
#     #It sends the following email to all users

#     if (datetime.today().date() == nextracetime - timedelta(days=1) and sent==0):
#         users = User.objects.all()
#         emails = []
#         for i in users:
#             emails.append(i.email)

#         subject = "Don't forget to submit predictions for the upcoming GP"
#         message = "Remember to sumbit your predictions before qualifying to earn double points and beat all your friends if you haven't already!!"
#         from_email =  settings.EMAIL_HOST_USER
#         to_emails = emails
#         for i in to_emails:
#             send_mail(subject, message, from_email, [i])

#         with open("reminder.txt", "w") as reminder:
#             reminder.write('1')
#         #it then stores 1 to indicate that the reminder email has already been sent and should not be sent again
#         #Until it is reset again on a Tuesday and then 1 day before the next race
#         print('email sent')
#     print('done')
#     return

      



    