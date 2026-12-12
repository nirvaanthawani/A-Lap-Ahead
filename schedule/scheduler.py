import os
from apscheduler.schedulers.background import BackgroundScheduler
#Imports a scheduler library

def start():
    if os.environ.get('RUN_MAIN', None) != 'true':
        return
    ## When you start app once, it actually starts twice, this makes it only happen on the second actual run

    from .schedulefunction import updatedb, emailreminder

    scheduler = BackgroundScheduler()
    updatedb() #Runs on start
    emailreminder()
    scheduler.add_job(updatedb, 'interval', minutes=15) #Runs every 15 minutes
    scheduler.add_job(emailreminder, 'interval', minutes=35) #Runs every 35 minutes
    #Both functions have checks so a check is carried out every 15 mins or 35 but the actual complexity of the 
    #function wont run unless required
    scheduler.start() #Starts the scheduler
    
