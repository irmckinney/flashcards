from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('decks/', views.deck_list, name='deck_list'),
    path('decks/<int:deck_id>/study/', views.study_deck, name='study_deck'),
    path('register/', views.register, name='register'),
    path('progress/', views.progress, name='progress'),
    path('decks/create/', views.create_deck, name='create_deck'),
    path('decks/<int:deck_id>/add-card/', views.add_flashcard, name='add_flashcard'),
]