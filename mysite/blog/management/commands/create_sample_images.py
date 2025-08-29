from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
import os
from PIL import Image as PILImage, ImageDraw, ImageFont
import io

from wagtail.images.models import Image
from blog.models import BlogPage, BlogPageGalleryImage


class Command(BaseCommand):
    help = 'Blog yazıları için basit örnek resimler oluşturur'

    def create_sample_image(self, text, width=800, height=600, color=(70, 130, 180)):
        """Metin içeren basit bir resim oluşturur"""
        img = PILImage.new('RGB', (width, height), color=color)
        draw = ImageDraw.Draw(img)
        
        # Metin ekle
        try:
            # Varsayılan font kullan
            font_size = 40
            # Yazı boyutunu ayarla
            text_width = len(text) * 20
            text_height = 40
            
            x = (width - text_width) // 2
            y = (height - text_height) // 2
            
            draw.text((x, y), text, fill=(255, 255, 255))
        except:
            # Font yükleme başarısız olursa basit yazı
            draw.text((50, height//2), text, fill=(255, 255, 255))
        
        # BytesIO'ya kaydet
        img_io = io.BytesIO()
        img.save(img_io, format='JPEG', quality=85)
        img_io.seek(0)
        
        return img_io.getvalue()

    def handle(self, *args, **options):
        self.stdout.write('Blog yazıları için örnek resimler oluşturuluyor...')
        
        # Resim verileri
        sample_images = [
            {
                'text': 'Saraybosna',
                'caption': 'Saraybosna\'nın büyüleyici tarihi merkezi',
                'color': (139, 69, 19)  # Kahverengi
            },
            {
                'text': 'Mostar Köprüsü',
                'caption': 'Neretva Nehri üzerindeki tarihi köprü',
                'color': (25, 25, 112)  # Midnight Blue
            },
            {
                'text': 'Plitvice Gölleri',
                'caption': 'Turkuaz rengi göller ve şelaleler',
                'color': (0, 128, 128)  # Teal
            },
            {
                'text': 'Belgrad',
                'caption': 'Tuna Nehri kenarından şehir manzarası',
                'color': (128, 0, 128)  # Purple
            },
            {
                'text': 'Balkan Yemekleri',
                'caption': 'Geleneksel Balkan lezzetleri',
                'color': (255, 69, 0)  # Red Orange
            },
            {
                'text': 'Dubrovnik',
                'caption': 'Adriyatik kıyısında tarihi surlar',
                'color': (30, 144, 255)  # Dodger Blue
            },
            {
                'text': 'Ljubljana',
                'caption': 'Slovenya\'nın yeşil başkenti',
                'color': (34, 139, 34)  # Forest Green
            },
            {
                'text': 'Bled Gölü',
                'caption': 'Masalımsı Bled Gölü ve adası',
                'color': (65, 105, 225)  # Royal Blue
            },
        ]
        
        blog_posts = BlogPage.objects.all()
        
        for i, post in enumerate(blog_posts):
            if i >= len(sample_images):
                break
                
            img_data = sample_images[i]
            
            try:
                # Zaten resmi var mı kontrol et
                if post.gallery_images.exists():
                    self.stdout.write(f'✓ Zaten resmi var: {post.title}')
                    continue
                
                # Resim oluştur
                image_content = self.create_sample_image(
                    img_data['text'],
                    color=img_data['color']
                )
                
                # Wagtail Image oluştur
                image_file = ContentFile(image_content)
                
                image = Image(
                    title=f"{post.title} - Örnek Resim"
                )
                
                image.file.save(
                    f"{post.slug}.jpg",
                    image_file,
                    save=True  # save=True olarak değiştir
                )
                
                # Blog yazısına galeri resmi olarak ekle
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
                f'Blog yazılarınız artık örnek resimlere sahip.'
            )
        )
