from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from datetime import date, timedelta
import random

from wagtail.models import Page, Site, Locale
from wagtail.images.models import Image
from wagtail import blocks
from wagtail.rich_text import RichText

from blog.models import BlogCategory, BlogIndexPage, BlogPage
from home.models import HomePage


class Command(BaseCommand):
    help = 'Balkan turu için örnek blog içerikleri oluşturur'

    def handle(self, *args, **options):
        self.stdout.write('Örnek kategori ve blog içerikleri oluşturuluyor...')
        
        # Varsayılan locale'i oluştur
        locale, created = Locale.objects.get_or_create(
            language_code=settings.LANGUAGE_CODE,
            defaults={'language_code': settings.LANGUAGE_CODE}
        )
        if created:
            self.stdout.write('✓ Varsayılan locale oluşturuldu')
        
        # Ana sayfayı bul
        try:
            home_page = Page.objects.filter(slug='home').first()
        except:
            home_page = Page.objects.filter(depth=2).first()
        
        if not home_page:
            self.stdout.write(self.style.ERROR('Ana sayfa bulunamadı!'))
            return

        # Kategorileri oluştur
        categories_data = [
            {'name': 'Şehir Gezileri', 'icon': 'fas fa-city'},
            {'name': 'Doğa ve Manzara', 'icon': 'fas fa-mountain'},
            {'name': 'Kültür ve Tarih', 'icon': 'fas fa-landmark'},
            {'name': 'Yemek ve İçecek', 'icon': 'fas fa-utensils'},
            {'name': 'Konaklama', 'icon': 'fas fa-bed'},
            {'name': 'Ulaşım', 'icon': 'fas fa-bus'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category, created = BlogCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={'icon': cat_data['icon']}
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'✓ Kategori oluşturuldu: {category.name}')

        # Blog ana sayfasını oluştur
        try:
            blog_index = BlogIndexPage.objects.get(slug='blog')
            created = False
        except BlogIndexPage.DoesNotExist:
            blog_index = BlogIndexPage(
                title='Balkan Turu Günlüğü',
                slug='blog',
                intro='<p>Balkanlarda geçirdiğimiz 21 günlük unutulmaz seyahatimizin hikayelerini sizlerle paylaşıyoruz. Her ülkenin kendine özgü güzelliklerini, lezzetlerini ve kültürünü keşfettiğimiz bu yolculukta yaşadıklarımızı okuyun.</p>',
            )
            home_page.add_child(instance=blog_index)
            blog_index.save_revision().publish()
            created = True
        
        if created:
            self.stdout.write('✓ Blog ana sayfası oluşturuldu')
        else:
            self.stdout.write('✓ Blog ana sayfası zaten mevcut')

        # Blog yazıları
        blog_posts_data = [
            {
                'title': 'Saraybosna: Doğu ile Batının Buluştuğu Şehir',
                'intro': 'Bosna Hersek\'in başkenti Saraybosna\'da geçirdiğimiz 3 gün boyunca tarihin izlerini takip ettik.',
                'category': 'Şehir Gezileri',
                'date': date.today() - timedelta(days=20),
                'body': [
                    ('heading', 'Başçarşı\'nın Büyüleyici Atmosferi'),
                    ('paragraph', RichText('<p>Saraybosna\'nın kalbi olan Başçarşı (Baščaršija), Osmanlı döneminden kalma taş sokakları ve geleneksel dükkânlarıyla bizi zamanda yolculuğa çıkardı. Kahve kokularının havada dans ettiği bu tarihi çarşıda saatler geçirdik.</p>')),
                    ('quote', 'Saraybosna, farklı kültürlerin harmonide yaşadığı nadir şehirlerden biri.'),
                    ('heading', 'Sevdah Müziği ve Bosna Kahvesi'),
                    ('paragraph', RichText('<p>Akşam vakitlerinde çay bahçelerinde dinlediğimiz Sevdah müziği ve geleneksel Bosna kahvesi deneyimi unutulmazdı. Özellikle Morića Han\'da içtiğimiz kahve ve eşlik eden lokum...</p>')),
                ]
            },
            {
                'title': 'Mostar Köprüsü: 400 Yıllık Mimari Harikası',
                'intro': 'UNESCO Dünya Mirası Listesi\'nde yer alan Mostar\'ın ünlü köprüsü ve çevresindeki tarihi yapıları keşfettik.',
                'category': 'Kültür ve Tarih',
                'date': date.today() - timedelta(days=18),
                'body': [
                    ('heading', 'Köprüden Atlayan Cesur Gençler'),
                    ('paragraph', RichText('<p>Neretva Nehri üzerindeki bu muhteşem köprüden atlayan gençleri izlemek hem heyecanlı hem de endişe vericiydi. Bu gelenek yüzyıllardır sürdürülüyor ve köprünün sembolü haline gelmiş.</p>')),
                    ('heading', 'Köprü Çevresindeki Tarihi Yapılar'),
                    ('paragraph', RichText('<p>Köprünün iki yakasındaki Osmanlı döneminden kalma evler ve dükkânlar, sanki bir açık hava müzesi gibiydi. Özellikle geleneksel el sanatları atölyeleri çok etkileyiciydi.</p>')),
                ]
            },
            {
                'title': 'Plitvice Gölleri: Doğanın Mavi-Yeşil Şöleni',
                'intro': 'Hırvatistan\'ın en ünlü milli parkı Plitvice Gölleri\'nde doğayla iç içe muhteşem bir gün geçirdik.',
                'category': 'Doğa ve Manzara',
                'date': date.today() - timedelta(days=15),
                'body': [
                    ('heading', 'Şelaleler ve Turkuaz Göller'),
                    ('paragraph', RichText('<p>16 göl ve sayısız şelaleden oluşan bu doğa harikası, her adımda farklı bir manzara sunuyor. Özellikle Veliki Slap şelalesi nefes kesici güzellikte.</p>')),
                    ('quote', 'Doğanın mükemmelliği karşısında insanın ne kadar küçük olduğunu anlıyorsunuz.'),
                    ('heading', 'Milli Park Keşfi'),
                    ('paragraph', RichText('<p>Ahşap yürüyüş yolları sayesinde göllerle direkt temas kurabiliyorsunuz. Su o kadar berrak ki, dipte yüzen balıkları rahatlıkla görebiliyorsunuz.</p>')),
                ]
            },
            {
                'title': 'Belgrad: Gece Hayatının Başkenti',
                'intro': 'Sırbistan\'ın başkenti Belgrad\'da hem tarihi keşfettik hem de ünlü gece hayatının tadını çıkardık.',
                'category': 'Şehir Gezileri',
                'date': date.today() - timedelta(days=13),
                'body': [
                    ('heading', 'Kalemegdan Kalesi ve Tuna Manzarası'),
                    ('paragraph', RichText('<p>Şehrin en yüksek noktasında yer alan Kalemegdan Kalesi\'nden Tuna ve Sava nehirlerinin birleştiği noktayı izlemek büyüleyiciydi. Gün batımında burada olmak ayrı bir güzellik.</p>')),
                    ('heading', 'Skadarlija: Belgrad\'ın Montmartre\'ı'),
                    ('paragraph', RichText('<p>Eski şehrin bu bohemyen semtinde geçirdiğimiz akşam, yerel müzik ve geleneksel Sırp yemekleriyle dolu unutulmaz bir deneyimdi.</p>')),
                ]
            },
            {
                'title': 'Balkan Mutfağının Lezzetli Yolculuğu',
                'intro': 'Her ülkede tattığımız yerel lezzetler ve unutulmaz yemek deneyimlerimiz.',
                'category': 'Yemek ve İçecek',
                'date': date.today() - timedelta(days=10),
                'body': [
                    ('heading', 'Çevapi: Balkanların Vazgeçilmez Lezzeti'),
                    ('paragraph', RichText('<p>Saraybosna\'dan Belgrad\'a kadar her şehirde tattığımız çevapi, kesinlikle Balkan mutfağının kraliçesi. Özellikle Saraybosna\'da Željo\'da yediğimiz çevapi unutulmazdı.</p>')),
                    ('heading', 'Burek ve Börek Çeşitleri'),
                    ('paragraph', RichText('<p>Kahvaltıdan akşam yemeğine kadar her öğünde karşımıza çıkan burek çeşitleri. Peynirli, etli, patatesli... Her biri bir lezzet şöleni.</p>')),
                    ('heading', 'Rakı ve Şlivovitz'),
                    ('paragraph', RichText('<p>Yerel alkollü içecekler deneyimi de yolculuğumuzun önemli bir parçasıydı. Özellikle ev yapımı şlivovitz\'ler unutulmazdı.</p>')),
                ]
            },
            {
                'title': 'Dubrovnik: Adriyatik\'in İncisi',
                'intro': 'Game of Thrones dizisinin de çekildiği bu muhteşem şehrin surları arasında kaybolmak.',
                'category': 'Kültür ve Tarih',
                'date': date.today() - timedelta(days=8),
                'body': [
                    ('heading', 'Eski Şehir Surları'),
                    ('paragraph', RichText('<p>2 kilometre uzunluğundaki sur duvarları üzerinde yürümek, hem tarihi hem de muhteşem Adriyatik manzarasını izlemek için harika bir deneyim. Özellikle gün batımında...</p>')),
                    ('heading', 'Stradun Caddesi'),
                    ('paragraph', RichText('<p>Eski şehrin ana caddesi Stradun, gündüzleri tarihi keşif, akşamları ise canlı sokak müzikleriyle dolu. Çevresindeki dar sokaklar da keşfedilmeye değer.</p>')),
                ]
            },
            {
                'title': 'Ljubljana: Yeşilin Her Tonunu Keşfetmek',
                'intro': 'Slovenya\'nın başkenti Ljubljana\'da bisikletlerle şehir turu ve doğa yürüyüşleri.',
                'category': 'Doğa ve Manzara',
                'date': date.today() - timedelta(days=5),
                'body': [
                    ('heading', 'Ljubljana Kalesi ve Şehir Manzarası'),
                    ('paragraph', RichText('<p>Funikülerle çıktığımız Ljubljana Kalesi\'nden şehrin panoramik manzarasını izlemek ve aşağıda kıvrılan Ljubljanica Nehri\'ni görmek büyüleyiciydi.</p>')),
                    ('heading', 'Yeşil Başkent'),
                    ('paragraph', RichText('<p>Ljubljana, Avrupa\'nın en yeşil başkentlerinden biri. Şehir merkezinde bile doğayla iç içe olmak mümkün. Bisiklet yolları ve parklar hayat kalitesini artırıyor.</p>')),
                ]
            },
            {
                'title': 'Bled Gölü: Masallardan Çıkmış Manzara',
                'intro': 'Slovenya\'nın en ünlü turistik noktası Bled Gölü\'nde romantik bir tekne turu.',
                'category': 'Doğa ve Manzara',
                'date': date.today() - timedelta(days=3),
                'body': [
                    ('heading', 'Göl Ortasındaki Ada Kilisesi'),
                    ('paragraph', RichText('<p>Geleneksel ahşap teknelerle (pletna) gölün ortasındaki küçük adaya gitmek ve çan çalma geleneğine katılmak çok özel bir deneyimdi.</p>')),
                    ('heading', 'Bled Kalesi ve Krem Şantili Pasta'),
                    ('paragraph', RichText('<p>Gölün üzerindeki kayalık üzerinde yükselen Bled Kalesi\'ni ziyaret ettikten sonra, ünlü Bled pastasını tatmak gerekiyor. Krem şantili bu lezzet gerçekten efsane!</p>')),
                ]
            },
        ]

        # Blog yazılarını oluştur
        for i, post_data in enumerate(blog_posts_data):
            try:
                # Zaten var mı kontrol et
                if BlogPage.objects.filter(slug=self.slugify(post_data['title'])).exists():
                    continue
                    
                blog_post = BlogPage(
                    title=post_data['title'],
                    slug=self.slugify(post_data['title']),
                    intro=post_data['intro'],
                    date=post_data['date'],
                    body=post_data['body']
                )
                
                blog_index.add_child(instance=blog_post)
                
                # Kategori ekle
                if post_data['category'] in categories:
                    blog_post.categories.add(categories[post_data['category']])
                
                # Bazı rastgele etiketler ekle
                tags = ['balkanlar', 'seyahat', 'gezi', 'kültür', 'tatil', 'keşif']
                selected_tags = random.sample(tags, random.randint(2, 4))
                for tag in selected_tags:
                    blog_post.tags.add(tag)
                
                blog_post.save()
                blog_post.save_revision().publish()
                
                self.stdout.write(f'✓ Blog yazısı oluşturuldu: {blog_post.title}')
                
            except Exception as e:
                self.stdout.write(f'✗ Hata: {post_data["title"]} - {str(e)}')

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Tamamlandı!\n'
                f'✓ {len(categories_data)} kategori oluşturuldu\n'
                f'✓ {len(blog_posts_data)} blog yazısı oluşturuldu\n'
                f'✓ Blog ana sayfası hazır\n\n'
                f'Admin panelinden içerikleri düzenleyebilir ve yeni yazılar ekleyebilirsiniz!'
            )
        )

    def slugify(self, text):
        """Türkçe karakterleri çevirerek slug oluştur"""
        import re
        
        # Türkçe karakter çevirimi
        turkish_chars = {
            'ç': 'c', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ş': 's', 'ü': 'u',
            'Ç': 'C', 'Ğ': 'G', 'İ': 'I', 'Ö': 'O', 'Ş': 'S', 'Ü': 'U'
        }
        
        for turkish, english in turkish_chars.items():
            text = text.replace(turkish, english)
        
        # Slug formatına çevir
        text = re.sub(r'[^\w\s-]', '', text).strip().lower()
        text = re.sub(r'[-\s]+', '-', text)
        
        return text
