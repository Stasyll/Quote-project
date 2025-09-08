from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Sum, F
from django.views.decorators.http import require_POST
import random
from .models import Quote, Source
from .forms import QuoteForm


def random_quote(request):
    total_weight = Quote.objects.aggregate(total=Sum('weight'))['total'] or 0

    if total_weight == 0:
        quote = None
    else:
        random_weight = random.uniform(0, total_weight)
        current = 0
        quotes = Quote.objects.all()

        for q in quotes:
            current += q.weight
            if current >= random_weight:
                quote = q
                break
        else:
            quote = Quote.objects.order_by('?').first()

    if quote:
        quote.views += 1
        quote.save()

    return render(request, 'quotes/random_quote.html', {'quote': quote})


@require_POST
def like_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id)
    quote.likes += 1
    quote.save()
    return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})


@require_POST
def dislike_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id)
    quote.dislikes += 1
    quote.save()
    return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})


def add_quote(request):
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                return redirect('quotes:random_quote')
            except Exception as e:
                form.add_error(None, f'Ошибка при сохранении: {str(e)}')
    else:
        form = QuoteForm()

    return render(request, 'quotes/add_quote.html', {'form': form})


def popular_quotes(request):
    quotes = Quote.objects.annotate(
        popularity_score=F('likes') - F('dislikes')
    ).order_by('-popularity_score')[:10]

    return render(request, 'quotes/popular_quotes.html', {'quotes': quotes})


def dashboard(request):
    total_quotes = Quote.objects.count()
    total_views = Quote.objects.aggregate(total=Sum('views'))['total'] or 0
    total_likes = Quote.objects.aggregate(total=Sum('likes'))['total'] or 0
    total_dislikes = Quote.objects.aggregate(total=Sum('dislikes'))['total'] or 0

    most_popular = Quote.objects.annotate(
        popularity_score=F('likes') - F('dislikes')
    ).order_by('-popularity_score')[:5]

    most_viewed = Quote.objects.order_by('-views')[:5]
    most_recent = Quote.objects.order_by('-created_at')[:5]

    context = {
        'total_quotes': total_quotes,
        'total_views': total_views,
        'total_likes': total_likes,
        'total_dislikes': total_dislikes,
        'most_popular': most_popular,
        'most_viewed': most_viewed,
        'most_recent': most_recent,
    }

    return render(request, 'quotes/dashboard.html', context)