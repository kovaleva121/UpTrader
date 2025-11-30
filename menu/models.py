from django.db import models
from django.urls import reverse, NoReverseMatch


class MenuItem(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название пункта')
    named_url = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Named URL',
        help_text='Имя named URL из urls.py'
    )
    explicit_url = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Явный URL',
        help_text='Явный URL (если нет named URL)'
    )
    menu_name = models.CharField(
        max_length=100,
        verbose_name='Название меню',
        help_text='Уникальное название меню для template tag'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Родительский пункт'
    )
    order = models.IntegerField(default=0, verbose_name='Порядок')

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Пункт меню'
        verbose_name_plural = 'Пункты меню'

    def __str__(self):
        return self.name

    def get_url(self):
        """Возвращает URL пункта меню"""
        if self.named_url:
            try:
                return reverse(self.named_url)
            except NoReverseMatch:
                return self.explicit_url or '#'
        return self.explicit_url or '#'

    def get_ancestors(self, ancestors=None):
        """Возвращает всех предков текущего пункта"""
        if ancestors is None:
            ancestors = []
        if self.parent:
            ancestors.append(self.parent)
            return self.parent.get_ancestors(ancestors)
        return ancestors
