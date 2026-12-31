from django.db import models
from wagtail.models import Page
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, TabbedInterface, ObjectList
from wagtail.search import index
from taggit.managers import TaggableManager


class Category(models.Model):

    """News categories — stored in English and Hindi"""
    name_en = models.CharField(max_length=100, verbose_name="Name (English)")
    name_hi = models.CharField(max_length=100, verbose_name="Name (Hindi)")
    slug_en = models.SlugField(unique=True, verbose_name="Slug (English)")
    slug_hi = models.SlugField(unique=True, verbose_name="Slug (Hindi)")
    icon = models.CharField(max_length=50, blank=True, help_text="Emoji icon e.g. ⚽")

    def __str__(self):
        return f"{self.name_en} / {self.name_hi}"

    def get_name(self, lang="en"):
        return self.name_hi if lang == "hi" else self.name_en

    def get_slug(self, lang="en"):
        return self.slug_hi if lang == "hi" else self.slug_en

    def live_articles(self):
        return self.articles.live().order_by("-first_published_at")[:4]

    class Meta:
        verbose_name_plural = "Categories"


class ArticleIndexPage(Page):

    """The homepage / listing page for articles"""
    intro_en = models.CharField(max_length=250, blank=True)
    intro_hi = models.CharField(max_length=250, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro_en"),
        FieldPanel("intro_hi"),
    ]

    def get_context(self, request):
        context = super().get_context(request)
        lang = request.LANGUAGE_CODE

        # Get published articles
        articles = ArticlePage.objects.live().order_by("-first_published_at")
        context["articles"] = articles
        context["lang"] = lang
        context["categories"] = Category.objects.all()
        return context


class ArticlePage(Page):

    """A single news article — the main model of your site"""

    # --- ENGLISH CONTENT ---
    title_en = models.CharField(max_length=255, verbose_name="Title (English)")
    summary_en = models.TextField(max_length=400, verbose_name="Summary (English)", blank=True)
    body_en = RichTextField(verbose_name="Body (English)")

    # --- HINDI CONTENT ---
    title_hi = models.CharField(max_length=255, verbose_name="Title (Hindi)")
    summary_hi = models.TextField(max_length=400, verbose_name="Summary (Hindi)", blank=True)
    body_hi = RichTextField(verbose_name="Body (Hindi)")

    # --- SHARED FIELDS ---
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="articles"
    )
    thumbnail = models.ForeignKey(
        "wagtailimages.Image",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="+"
    )
    is_breaking = models.BooleanField(default=False, verbose_name="Breaking News?")
    is_featured = models.BooleanField(default=False, verbose_name="Featured on Homepage?")
    view_count = models.PositiveIntegerField(default=0, editable=False)

    # SEO Fields
    meta_title_en = models.CharField(max_length=70, blank=True)
    meta_title_hi = models.CharField(max_length=70, blank=True)
    meta_desc_en = models.CharField(max_length=160, blank=True)
    meta_desc_hi = models.CharField(max_length=160, blank=True)

    # --- SEARCH INDEX ---
    search_fields = Page.search_fields + [
        index.SearchField("title_en"),
        index.SearchField("title_hi"),
        index.SearchField("body_en"),
        index.SearchField("body_hi"),
        index.FilterField("category"),
    ]

    # --- ADMIN PANELS (Two tabs: English & Hindi) ---
    english_panels = [
        FieldPanel("title_en"),
        FieldPanel("summary_en"),
        FieldPanel("body_en"),
        FieldPanel("meta_title_en"),
        FieldPanel("meta_desc_en"),
    ]
    hindi_panels = [
        FieldPanel("title_hi"),
        FieldPanel("summary_hi"),
        FieldPanel("body_hi"),
        FieldPanel("meta_title_hi"),
        FieldPanel("meta_desc_hi"),
    ]
    settings_panels = [
        FieldPanel("title"),
        FieldPanel("category"),
        FieldPanel("thumbnail"),
        FieldPanel("is_breaking"),
        FieldPanel("is_featured"),
    ]

    edit_handler = TabbedInterface([
        ObjectList(english_panels, heading="English Content"),
        ObjectList(hindi_panels, heading="हिन्दी Content"),
        ObjectList(settings_panels, heading="Settings"),
        ObjectList(Page.promote_panels, heading="SEO/Promote"),
    ])

    def get_title(self, lang="en"):
        return self.title_hi if lang == "hi" else self.title_en

    def get_summary(self, lang="en"):
        return self.summary_hi if lang == "hi" else self.summary_en

    def get_body(self, lang="en"):
        return self.body_hi if lang == "hi" else self.body_en

    def get_context(self, request):
        context = super().get_context(request)
        lang = request.LANGUAGE_CODE

        # Increment view counter
        ArticlePage.objects.filter(pk=self.pk).update(view_count=models.F('view_count') + 1)
        context["lang"] = lang
        context["title"] = self.get_title(lang)
        context["summary"] = self.get_summary(lang)
        context["body"] = self.get_body(lang)
        context["meta_title"] = (self.meta_title_hi if lang == "hi" else self.meta_title_en) or context["title"]
        context["meta_desc"] = (self.meta_desc_hi if lang == "hi" else self.meta_desc_en) or context["summary"]

        # Related articles in same category
        context["related"] = ArticlePage.objects.live().filter(category=self.category).exclude(pk=self.pk)[:4]
        return context

    class Meta:
        verbose_name = "Article"
