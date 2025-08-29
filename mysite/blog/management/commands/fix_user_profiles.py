from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from wagtail.users.models import UserProfile


class Command(BaseCommand):
    help = 'Kullanıcı profili sorununu çözer'

    def handle(self, *args, **options):
        self.stdout.write('UserProfile sorununu çözüyorum...')
        
        # Tüm kullanıcılar için profil oluştur
        for user in User.objects.all():
            try:
                # Eğer profil yoksa oluştur
                profile, created = UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'keyboard_shortcuts': False,  # Varsayılan değer
                        'preferred_language': 'tr',   # Türkçe
                    }
                )
                if created:
                    self.stdout.write(f'✓ Profil oluşturuldu: {user.username}')
                else:
                    # Eğer keyboard_shortcuts alanı boşsa güncelle
                    if profile.keyboard_shortcuts is None:
                        profile.keyboard_shortcuts = False
                        profile.save()
                        self.stdout.write(f'✓ Profil güncellendi: {user.username}')
                    else:
                        self.stdout.write(f'✓ Profil zaten mevcut: {user.username}')
                        
            except Exception as e:
                self.stdout.write(f'✗ Hata {user.username}: {str(e)}')
        
        self.stdout.write(
            self.style.SUCCESS('✅ UserProfile sorunu çözüldü!')
        )
