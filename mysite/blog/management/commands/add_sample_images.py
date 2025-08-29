from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
import os
import requests
from io import BytesIO
from PIL import Image as PILImage

from wagtail.images.models import Image
from blog.models import BlogPage


class Command(BaseCommand):
    help = 'Blog yazıları için örnek resimler ekler'

    def handle(self, *args, **options):
        self.stdout.write('Blog yazıları için örnek resimler ekleniyor...')
        
        # Örnek resim URL'leri (ücretsiz placeholder servisleri)
        sample_images = [
            {
                'title': 'Saraybosna Manzarası',
                'url': 'https://picsum.photos/800/600?random=1',
                'caption': 'Saraybosna\'nın büyüleyici tarihi merkezi'
            },
            {
                'title': 'Mostar Köprüsü',
                'url': 'https://picsum.photos/800/600?random=2',
                'caption': 'Neretva Nehri üzerindeki tarihi köprü'
            },
            {
                'title': 'Plitvice Şelaleleri',
                'url': 'https://picsum.photos/800/600?random=3',
                'caption': 'Turkuaz rengi göller ve şelaleler'
            },
            {
                'title': 'Belgrad Manzarası',
                'url': 'https://picsum.photos/800/600?random=4',
                'caption': 'Tuna Nehri kenarından şehir manzarası'
            },
            {
                'title': 'Balkan Yemekleri',
                'url': 'https://picsum.photos/800/600?random=5',
                'caption': 'Geleneksel Balkan lezzetleri'
            },
            {
                'title': 'Dubrovnik Surları',
                'url': 'https://picsum.photos/800/600?random=6',
                'caption': 'Adriyatik kıyısında tarihi surlar'
            },
            {
                'title': 'Ljubljana Merkez',
                'url': 'https://picsum.photos/800/600?random=7',
                'caption': 'Slovenya\'nın yeşil başkenti'
            },
            {
                'title': 'Bled Gölü',
                'url': 'https://picsum.photos/800/600?random=8',
                'caption': 'Masalımsı Bled Gölü ve adası'
            },
        ]
        
        blog_posts = BlogPage.objects.all()
        
        for i, (post, img_data) in enumerate(zip(blog_posts, sample_images)):
            try:
                # Resmi indir
                response = requests.get(img_data['url'], timeout=10)
                if response.status_code == 200:
                    # Resmi Wagtail'e kaydet
                    image_file = ContentFile(response.content)
                    
                    # PIL ile resim boyutlarını al
                    pil_image = PILImage.open(BytesIO(response.content))
                    width, height = pil_image.size
                    
                    image = Image(
                        title=img_data['title'],
                        width=width,
                        height=height,
                        file=image_file
                    )
                    image.file.save(
                        f"{post.slug}-{i+1}.jpg",
                        image_file,
                        save=False
                    )
                    image.save()
                    
                    # Blog yazısına galeri resmi olarak ekle
                    from blog.models import BlogPageGalleryImage
                    gallery_image = BlogPageGalleryImage(
                        page=post,
                        image=image,
                        caption=img_data['caption']
                    )
                    gallery_image.save()
                    
                    self.stdout.write(f'✓ Resim eklendi: {post.title}')
                    
            except Exception as e:
                self.stdout.write(f'✗ Resim eklenemedi {post.title}: {str(e)}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Resim ekleme işlemi tamamlandı!\n'
                f'Blog yazılarınız artık resimlere sahip.'
            )
        )
