from django.db import models
from django.contrib.auth.models import User  # Для менеджеров


# 1. Поставщики
class Supplier(models.Model):
    TYPE_CHOICES = [
        ('raw', 'Сырье'),
        ('equipment', 'Оборудование'),
        ('packaging', 'Упаковка'),
    ]

    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование', max_length=200)
    inn = models.CharField('ИНН', max_length=12)

    def __str__(self):
        return self.name


# 2. Материалы (сырье)
class Material(models.Model):
    name = models.CharField('Наименование', max_length=200)
    type = models.CharField('Тип', max_length=100)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, verbose_name='Поставщик')
    package_quantity = models.IntegerField('Количество в упаковке', default=1)
    unit = models.CharField('Единица измерения', max_length=20, default='шт.')
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Изображение', upload_to='materials/', blank=True)
    cost = models.DecimalField('Стоимость', max_digits=10, decimal_places=2)
    stock_quantity = models.IntegerField('Количество на складе')
    min_quantity = models.IntegerField('Минимальное допустимое количество')

    def __str__(self):
        return self.name


# 3. Продукция
class Product(models.Model):
    TYPE_CHOICES = [
        ('laminate', 'Ламинат'),
        ('parquet', 'Паркет'),
        ('linoleum', 'Линолеум'),
        ('tile', 'Плитка'),
    ]

    article = models.CharField('Артикул', max_length=50, unique=True)
    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование', max_length=200)
    description = models.TextField('Описание', blank=True)
    image = models.ImageField('Изображение', upload_to='products/', blank=True)
    min_price = models.DecimalField('Мин. стоимость для партнера', max_digits=10, decimal_places=2)
    length = models.DecimalField('Длина упаковки, мм', max_digits=8, decimal_places=2, default=0)
    width = models.DecimalField('Ширина упаковки, мм', max_digits=8, decimal_places=2, default=0)
    height = models.DecimalField('Высота упаковки, мм', max_digits=8, decimal_places=2, default=0)
    weight_without = models.DecimalField('Вес без упаковки, кг', max_digits=6, decimal_places=2, default=0)
    weight_with = models.DecimalField('Вес с упаковкой, кг', max_digits=6, decimal_places=2, default=0)
    certificate = models.FileField('Сертификат качества', upload_to='certificates/', blank=True)
    standard_number = models.CharField('Номер стандарта', max_length=50, blank=True)
    manufacturing_time = models.IntegerField('Время изготовления (дней)')
    cost_price = models.DecimalField('Себестоимость', max_digits=10, decimal_places=2, default=0)
    workshop_number = models.CharField('Номер цеха', max_length=10, default='1')
    workers_count = models.IntegerField('Количество человек на производстве', default=0)
    materials = models.ManyToManyField(Material, verbose_name='Необходимые материалы', blank=True)

    def __str__(self):
        return f"{self.article} - {self.name}"


# 4. Партнеры
class Partner(models.Model):
    TYPE_CHOICES = [
        ('retail', 'Розничный магазин'),
        ('wholesale', 'Оптовый магазин'),
        ('online', 'Интернет-магазин'),
        ('dealer', 'Дилер'),
    ]

    type = models.CharField('Тип', max_length=20, choices=TYPE_CHOICES)
    name = models.CharField('Наименование компании', max_length=200)
    legal_address = models.CharField('Юридический адрес', max_length=300, blank=True)
    inn = models.CharField('ИНН', max_length=12)
    director = models.CharField('ФИО директора', max_length=200)
    email = models.EmailField('Email')
    phone = models.CharField('Телефон', max_length=20)
    logo = models.ImageField('Логотип', upload_to='partners/logos/', blank=True)
    rating = models.IntegerField('Рейтинг', default=0)
    sales_places = models.TextField('Места продаж', blank=True)
    total_sales_volume = models.DecimalField('Общий объем продаж', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    def __str__(self):
        return self.name


# 5. Заявки
class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('awaiting_payment', 'Ожидает предоплаты'),
        ('in_production', 'В производстве'),
        ('ready', 'Готова к отгрузке'),
        ('fulfilled', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]

    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, verbose_name='Партнер')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='Менеджер')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    total_amount = models.DecimalField('Сумма', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    payment_deadline = models.DateTimeField('Дедлайн оплаты', blank=True, null=True)
    is_prepaid = models.BooleanField('Предоплата внесена', default=False)

    def __str__(self):
        return f"Заявка #{self.id} от {self.partner.name}"


# 6. Позиции заявки (связь Заявки и Продукции)
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Заявка', related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Продукция')
    quantity = models.IntegerField('Количество')
    unit_price = models.DecimalField('Цена за единицу', max_digits=10, decimal_places=2)
    production_date = models.DateField('Дата производства', blank=True, null=True)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    @property
    def total(self):
        return self.quantity * self.unit_price