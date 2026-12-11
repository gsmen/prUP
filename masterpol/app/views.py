from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Count, Q, F
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta

from .models import Partner, Product, Material, Order, OrderItem
from .forms import PartnerForm, OrderForm, OrderItemForm


def home(request):
    """Главная страница (Дашборд)"""
    # Получаем статистику
    partners_count = Partner.objects.count()
    orders_count = Order.objects.count()

    # Активные заявки (ожидают оплаты или в производстве)
    active_orders = Order.objects.filter(
        status__in=['awaiting_payment', 'in_production']
    ).count()

    # Материалы в дефиците (остаток меньше минимального)
    low_stock_materials = Material.objects.filter(
        stock_quantity__lt=F('min_quantity')
    ).count()

    # Последние 5 заявок
    recent_orders = Order.objects.select_related('partner').order_by('-created_at')[:5]

    context = {
        'partners_count': partners_count,
        'orders_count': orders_count,
        'active_orders': active_orders,
        'low_stock_materials': low_stock_materials,
        'recent_orders': recent_orders,
    }
    return render(request, 'home.html', context)


def partners_list(request):
    """Список партнёров"""
    partners = Partner.objects.all()

    # Фильтрация по типу (если передан GET-параметр)
    partner_type = request.GET.get('type')
    if partner_type:
        partners = partners.filter(type=partner_type)

    # Статистика для дашборда партнёров
    stats = {
        'total': partners.count(),
        'total_orders': Order.objects.filter(partner__in=partners).count(),
        'total_revenue': Order.objects.filter(
            partner__in=partners, status='fulfilled'
        ).aggregate(total=Sum('total_amount'))['total'] or 0,
    }

    context = {
        'partners': partners,
        'stats': stats,
    }
    return render(request, 'partners.html', context)


@login_required
def add_partner(request):
    """Создание нового партнёра"""
    if request.method == 'POST':
        form = PartnerForm(request.POST, request.FILES)
        if form.is_valid():
            partner = form.save()
            messages.success(request, f'Партнёр «{partner.name}» успешно добавлен!')
            return redirect('partners_list')
        else:
            messages.error(request, 'Ошибка при заполнении формы. Проверьте данные.')
    else:
        form = PartnerForm()

    return render(request, 'add_partner.html', {'form': form})


def orders_list(request):
    """Реестр заявок"""
    orders = Order.objects.select_related('partner').all()

    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    context = {
        'orders': orders,
        'current_status': status_filter,
    }
    return render(request, 'orders.html', context)


@login_required
def add_order(request):
    """Создание новой заявки"""
    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        item_form = OrderItemForm(request.POST)

        if order_form.is_valid() and item_form.is_valid():
            # 1. Сохраняем заявку
            order = order_form.save(commit=False)
            order.manager = request.user  # Привязываем текущего менеджера
            order.payment_deadline = timezone.now() + timedelta(days=3)  # Дедлайн 3 дня
            order.save()

            # 2. Сохраняем позицию заявки
            item = item_form.save(commit=False)
            item.order = order
            item.save()

            # 3. Пересчитываем общую сумму заявки
            order.total_amount = item.quantity * item.unit_price
            order.save()

            messages.success(request,
                             f'Заявка #{order.id} успешно создана! Дедлайн оплаты: {order.payment_deadline.strftime("%d.%m.%Y")}.')
            return redirect('orders_list')
        else:
            messages.error(request, 'Ошибка при заполнении формы. Проверьте данные.')
    else:
        order_form = OrderForm()
        item_form = OrderItemForm()

    context = {
        'order_form': order_form,
        'item_form': item_form,
    }
    return render(request, 'add_order.html', context)


def order_detail(request, order_id):
    """Детальная страница заявки"""
    order = get_object_or_404(
        Order.objects.select_related('partner', 'manager'),
        pk=order_id
    )
    items = order.items.select_related('product').all()

    # Считаем общую сумму по позициям
    items_total = sum(item.quantity * item.unit_price for item in items)

    context = {
        'order': order,
        'items': items,
        'items_total': items_total,
    }
    return render(request, 'order_detail.html', context)