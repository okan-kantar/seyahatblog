from django.db import models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django import forms

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField, StreamField
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.search import index
from wagtail.snippets.models import register_snippet
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock

from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase


# Kategoriler için snippet
@register_snippet
class BlogCategory(models.Model):
    name = models.CharField("Kategori Adı", max_length=255)
    icon = models.CharField("İkon CSS Sınıfı", max_length=255, blank=True, help_text="Örn: fas fa-map-marker-alt")
    
    panels = [
        FieldPanel('name'),
        FieldPanel('icon'),
    ]
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = 'Blog Kategorileri'
        verbose_name = 'Blog Kategorisi'


# Blog etiketleri
class BlogPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'BlogPage',
        related_name='tagged_items',
        on_delete=models.CASCADE
    )


# Blog galeri resimleri
class BlogPageGalleryImage(Orderable):
    page = ParentalKey('BlogPage', on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+'
    )
    caption = models.CharField("Resim Açıklaması", blank=True, max_length=250)
    
    panels = [
        FieldPanel('image'),
        FieldPanel('caption'),
    ]


# Ana blog sayfası (liste sayfası)
class BlogIndexPage(Page):
    intro = RichTextField("Giriş Metni", blank=True)
    
    content_panels = Page.content_panels + [
        FieldPanel('intro'),
    ]
    
    def get_context(self, request):
        context = super().get_context(request)
        
        # Tüm blog sayfalarını getir
        blog_posts = BlogPage.objects.child_of(self).live().order_by('-first_published_at')
        
        # Kategori filtreleme
        category = request.GET.get('category')
        if category:
            blog_posts = blog_posts.filter(categories__name=category)
        
        # Sayfalama
        paginator = Paginator(blog_posts, 6)  # Sayfa başına 6 gönderi
        page = request.GET.get('page')
        try:
            posts = paginator.page(page)
        except PageNotAnInteger:
            posts = paginator.page(1)
        except EmptyPage:
            posts = paginator.page(paginator.num_pages)
        
        context['posts'] = posts
        context['categories'] = BlogCategory.objects.all()
        
        return context


# Blog içerik sayfası
class BlogPage(Page):
    date = models.DateField("Gönderi Tarihi")
    intro = models.CharField("Giriş", max_length=250)
    body = StreamField([
        ('heading', blocks.CharBlock(form_classname="title", icon="title")),
        ('paragraph', blocks.RichTextBlock(icon="pilcrow")),
        ('image', ImageChooserBlock(icon="image")),
        ('quote', blocks.BlockQuoteBlock(icon="openquote")),
    ], use_json_field=True)
    
    tags = ClusterTaggableManager(through=BlogPageTag, blank=True)
    categories = ParentalManyToManyField('blog.BlogCategory', blank=True)
    
    # Arama alanları
    search_fields = Page.search_fields + [
        index.SearchField('intro'),
        index.SearchField('body'),
    ]
    
    content_panels = Page.content_panels + [
        MultiFieldPanel([
            FieldPanel('date'),
            FieldPanel('tags'),
            FieldPanel('categories', widget=forms.CheckboxSelectMultiple),
        ], heading="Blog bilgileri"),
        FieldPanel('intro'),
        FieldPanel('body'),
        InlinePanel('gallery_images', label="Galeri Resimleri"),
    ]
    
    def main_image(self):
        gallery_item = self.gallery_images.first()
        if gallery_item:
            return gallery_item.image
        else:
            return None
    
    def get_context(self, request):
        context = super().get_context(request)
        
        # İlgili gönderiler (aynı kategorilerden)
        related_posts = BlogPage.objects.live().exclude(id=self.id)
        if self.categories.exists():
            related_posts = related_posts.filter(
                categories__in=self.categories.all()
            ).distinct()[:3]
        else:
            related_posts = related_posts[:3]
        
        context['related_posts'] = related_posts
        return context
