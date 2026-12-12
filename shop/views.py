from django.shortcuts import render, redirect
from schedule.models import Driver
from accounts.models import Account
from .models import inventory
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from random import randint
from ddgs import DDGS
from django.conf import settings




@login_required
def open_pack(request):
    #Gets all ids of drivers that are available
    with open("driver_ids.txt", "r") as ids:
        driver_ids = [(line.strip()) for line in ids]
    drivers = Driver.objects.using('f1db').filter(id__in=driver_ids)
    #Gets all their objects

    account = Account.objects.get(user = request.user)
    if account.currency >= 50: #Checks you have enough currency
        account.currency -= 50
        account.save() 
        random = randint(0, len(drivers)-1)
        selected_driver = drivers[random] #Picks a random driver and adds him to inventory if not there already
        inventory.objects.get_or_create(user= request.user, driver_id = selected_driver.id)
        messages.success(request, f'You got {selected_driver.name}!')
        return redirect('my_drivers')
    else:
        messages.warning(request, "You don’t have enough PitCoins to open a pack.")
        return redirect('my_drivers') 
        

@login_required
def view_my_drivers(request):
    account = Account.objects.get(user = request.user)
    inv = inventory.objects.filter(user=request.user)
    ids = []
    for i in inv:
        ids.append(i.driver_id)
    #Gets ids of all drivers in inventory and then driver objects
    drivers=Driver.objects.using('f1db').filter(id__in=ids)

    driverdetails = []
    for i in drivers:
        driverdetails.append([i.name, i.total_race_wins, f'/static/driver_images/{i.id}.png']) 
        #Gets name, total race wins and image path from static folder

    totalnum = len(drivers)
    return render(request, 'mydrivers.html', {'drivers':driverdetails,
                                              'account': account,
                                              'totalnum': totalnum})
    
        