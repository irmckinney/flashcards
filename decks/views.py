
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from datetime import timedelta

from .models import Deck, Flashcard
from tracking.models import StudyProgress


def home(request):
    return render(request, 'home.html')


def deck_list(request):
    decks = Deck.objects.all().prefetch_related('flashcards')

    return render(request, 'deck_list.html', {
        'decks': decks
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {
        'form': form
    })


@login_required
def study_deck(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    cards = list(deck.flashcards.all())

    if not cards:
        return render(request, 'study.html', {
            'deck': deck,
            'card': None
        })

    try:
        index = int(request.GET.get('card', 0))
    except (ValueError, TypeError):
        index = 0

    index = max(0, min(index, len(cards) - 1))
    card = cards[index]

    progress, created = StudyProgress.objects.get_or_create(
        user=request.user,
        flashcard=card
    )

    if request.method == 'POST':
        status = request.POST.get('status')

        if status in ['known', 'learning']:
            progress.is_known = (status == 'known')
            progress.review_count += 1
            progress.last_reviewed = timezone.now()

            if progress.is_known:
                progress.next_review = timezone.now() + timedelta(days=1)
            else:
                progress.next_review = None

            progress.save()

        return redirect(
            f'/decks/{deck.id}/study/?card={index}'
        )

    return render(request, 'study.html', {
        'deck': deck,
        'card': card,
        'progress': progress,
        'index': index,
        'total': len(cards),
        'previous': index - 1,
        'next': index + 1
    })


@login_required
def progress(request):
    records = StudyProgress.objects.filter(
        user=request.user
    ).select_related(
        'flashcard',
        'flashcard__deck'
    )

    return render(request, 'progress.html', {
        'records': records
    })
@login_required
def create_deck(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')

        if title:
            Deck.objects.create(
                title=title,
                description=description,
                owner=request.user
            )
            return redirect('deck_list')

    return render(request, 'create_deck.html')


@login_required
def add_flashcard(request, deck_id):
    deck = get_object_or_404(
        Deck,
        id=deck_id,
        owner=request.user
    )

    if request.method == 'POST':
        question = request.POST.get('question')
        answer = request.POST.get('answer')

        if question and answer:
            Flashcard.objects.create(
                deck=deck,
                question=question,
                answer=answer
            )
            return redirect('add_flashcard', deck_id=deck.id)

    return render(request, 'add_flashcard.html', {
        'deck': deck
    })