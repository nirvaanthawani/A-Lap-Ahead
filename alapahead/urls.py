"""
URL configuration for alapahead project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.views.generic import TemplateView
from accounts.views import register, loginuser, logoutuser, accountview
from schedule.views import displayschedule
from predictions.views import make_prediction, see_prediction, see_past_prediction
from django.contrib.auth import views as auth_views
from leagues.views import leagues_page, league_details, create_league, join_league, league_admin, delete_user, transfer_admin, delete_league, leaguehistory, otherspredictions
from shop.views import view_my_drivers, open_pack
from homepage.views import view_home, custom_404
#Above each of the methods from each of the views of each of my apps is imported

#Below, for each page in my website I have created the url that should link to the respective method
urlpatterns = [
    path('admin/', admin.site.urls), #Auto-generated
    path('', view_home, name='home'),
    path('telemetry/', TemplateView.as_view(template_name="telemetry.html"), name='telemetry'), #There is no logic on this page so I can use Djnago's Template View to run the template directly without a view
    path('drivers/', view_my_drivers, name='my_drivers'),
    #For instance if you go to /drivers/ it will run the view_my_drivers method. This runs logic and at the end the page is rendered, I have named the page for easier rerouting
    path('drivers/open_pack', open_pack, name='open_pack'),
    path('how-to-play/', TemplateView.as_view(template_name="howtoplay.html"), name='how_to_play'),
    path('register/', register, name='register'),
    path('login/', loginuser, name='login' ),
    path('logout/', logoutuser, name = 'logout'),
    path('account/',accountview, name = 'account'),
    path('passwordreset/', auth_views.PasswordResetView.as_view(), name='password_reset'),  ###Djnagos inbuilt forgot password system taken from documentation
    path('passwordreset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    path('schedule/', displayschedule, name='schedule'),
    #As there is a lot of different possibilites for the year, I have generated 1 url path which works for all
    #The make predicition function is made to get the year and round from the url
    path('predict/<int:year>/<int:round>/', make_prediction, name='make_prediction'),
    path('predictions/<int:year>/<int:round>/', see_prediction, name='see_predictions'),
    path('pastpredictions/<int:year>/<int:round>/', see_past_prediction, name='see_past_predictions'),
    path('leagues/', leagues_page, name='leagues'),
    path('leagues/<int:league_id>/', league_details, name='leaguesdetails'),
    path('leagues/create_league', create_league, name='createleague'),
    path('leagues/join_league', join_league, name='joinleague' ),
    path('leagues/leagueadmin/<int:league_id>/', league_admin, name='leagueadmin'),
    path('league/leagueadmin/<int:league_id>/deleteuser/<int:user_id>', delete_user, name='deleteuser'),
    path('league/leagueadmin/<int:league_id>/transferadmin/<int:user_id>', transfer_admin, name='transferadmin'),
    path('leagues/leagueadmin/<int:league_id>/deleteleague', delete_league, name='deleteleague'),
    path('leagues/<int:league_id>/leaguehistory/<int:race_id>', leaguehistory, name='leaguehistory'),
    path('leagues/pastpredictions/<int:user_id>/<int:race_id>', otherspredictions, name='otherspredictions'),
    path('<path:path>/', custom_404) #Used to catch all other URLs and display a custom 'Page does not exist'
    #For all the above they are dynamic urls as each webpage follows the same view just with different parameters
]

