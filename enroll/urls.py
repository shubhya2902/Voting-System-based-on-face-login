from django.urls import path,include
from . import views


urlpatterns = [
        path('', views.index,name='navbar'),
        path('user_login/', views.user_login,name='user_login'),
        path('user_registration/', views.user_registration,name='user_registration'),
        path('admin_login/', views.admin_login,name='admin_login'),
        path('logout/', views.logout,name='logout'),
        path('admin_registration/', views.admin_registration,name='admin_registration'),
        path('admin_login/', views.admin_login,name='admin_login'),
        path('admin_logout/', views.admin_logout,name='admin_logout'),
        path('userhome/', views.userhome,name='userhome'),
        path('admin_home/', views.admin_home,name='admin_home'),
        path('user_contact/', views.user_contact,name='user_contact'),
        path('user_about/', views.user_about,name='user_about'),
        path('view_user/', views.view_user,name='view_user'),


        path('select-election/',views.selectelection,name='select-election'),
        path('submit-area1/', views.submit_area1, name='submit_area1'),
        path('submit-area/', views.submit_area, name='submit_area'),
        path('submit-party-vote/', views.submit_party_vote, name='submit_party_vote'),
        path('results/', views.election_results, name='election_results'),
        path('create-election/', views.create_election_view, name='create_election'),

        path('view-elections/',views.view_elections,name='view_elections'),

        path('stop-election/<int:elc_id>/', views.stopelection, name="stop-election"),
        path('start-election/<int:elc_id>/', views.startelection, name="start-election"),

        path('delete-election/<int:elc_id>/',views.deleteelection,name='delete-election'),



path('face_login/', views.face_login, name='face_login'),



        ]