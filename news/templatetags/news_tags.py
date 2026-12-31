from django import template

register = template.Library()

@register.filter
def title_in(article, lang):
    return article.get_title(lang or "en")

@register.filter
def summary_in(article, lang):
    return article.get_summary(lang or "en")

@register.filter
def name_in(category, lang):
    return category.get_name(lang or "en")

@register.filter
def slug_in(category, lang):
    return category.get_slug(lang or "en")