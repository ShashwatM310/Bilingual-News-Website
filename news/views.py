from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import ArticlePage, Category


def category_detail(request, slug):
    category = get_object_or_404(Category, Q(slug_en=slug) | Q(slug_hi=slug))
    lang = request.LANGUAGE_CODE
    articles = ArticlePage.objects.live().filter(category=category).order_by("-first_published_at")
    return render(request, "news/category_page.html", {
        "category": category,
        "articles": articles,
        "categories": Category.objects.all(),
        "lang": lang,
    })