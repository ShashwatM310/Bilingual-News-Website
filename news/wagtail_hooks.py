from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from .models import Category

class CategorySnippetViewSet(SnippetViewSet):
    model = Category
    list_display = ["name_en", "name_hi", "slug_en"]
    search_fields = ["name_en", "name_hi"]

register_snippet(CategorySnippetViewSet)