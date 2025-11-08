from django.urls import path
from . import views

app_name = 'analysis'

urlpatterns = [
    path('conversations/', views.upload_conversation, name='upload_conversation'),
    path('analyse/', views.trigger_analysis, name='trigger_analysis'),
    path('reports/', views.get_reports, name='get_reports'),
]

