from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Source(models.Model):
    SOURCE_TYPES = [
        ('movie', 'Фильм'),
        ('book', 'Книга'),
        ('series', 'Сериал'),
        ('other', 'Другое'),
    ]

    name = models.CharField(max_length=200, verbose_name="Название")
    type = models.CharField(max_length=10, choices=SOURCE_TYPES, verbose_name="Тип")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['name', 'type']

    def __str__(self):
        return f"{self.get_type_display()}: {self.name}"

    def clean(self):
        if self.pk:
            if self.quote_set.count() >= 3:
                raise ValidationError("У одного источника не может быть больше 3 цитат")


class Quote(models.Model):
    text = models.TextField(verbose_name="Текст цитаты")
    source = models.ForeignKey(Source, on_delete=models.CASCADE, verbose_name="Источник")
    weight = models.IntegerField(default=1, verbose_name="Вес (чем больше, тем чаще показывается)")
    likes = models.IntegerField(default=0, verbose_name="Лайки")
    dislikes = models.IntegerField(default=0, verbose_name="Дизлайки")
    views = models.IntegerField(default=0, verbose_name="Просмотры")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['text', 'source']

    def __str__(self):
        return f"{self.text[:50]}... ({self.source})"

    def clean(self):
        if Quote.objects.filter(text=self.text, source=self.source).exclude(pk=self.pk).exists():
            raise ValidationError("Цитата с таким текстом и источником уже существует")

    @property
    def popularity(self):
        return self.likes - self.dislikes


class QuoteView(models.Model):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)