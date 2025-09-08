from django import forms
from django.core.exceptions import ValidationError
from .models import Quote, Source


class QuoteForm(forms.Form):
    source_name = forms.CharField(
        max_length=200,
        label="Название источника",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Название фильма/книги',
            'required': True
        })
    )
    source_type = forms.ChoiceField(
        choices=Source.SOURCE_TYPES,
        label="Тип источника",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'required': True
        })
    )
    text = forms.CharField(
        label="Текст цитаты",
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Введите текст цитаты',
            'required': True
        })
    )
    weight = forms.IntegerField(
        label="Вес цитаты",
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        source_name = cleaned_data.get('source_name')
        source_type = cleaned_data.get('source_type')
        text = cleaned_data.get('text')

        if not all([source_name, source_type, text]):
            return cleaned_data

        try:
            source, created = Source.objects.get_or_create(
                name=source_name,
                type=source_type,
                defaults={'name': source_name, 'type': source_type}
            )

            if not created and source.quote_set.count() >= 3:
                raise ValidationError(f'У источника "{source_name}" уже максимальное количество цитат (3)')

            if Quote.objects.filter(text=text, source=source).exists():
                raise ValidationError('Цитата с таким текстом и источником уже существует')

            cleaned_data['source'] = source

        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(f'Ошибка при обработке источника: {str(e)}')

        return cleaned_data

    def save(self):
        cleaned_data = self.cleaned_data
        source = cleaned_data['source']

        quote = Quote.objects.create(
            text=cleaned_data['text'],
            source=source,
            weight=cleaned_data['weight'],
            likes=0,
            dislikes=0,
            views=0
        )
        return quote