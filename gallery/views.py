from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, get_object_or_404

from .models import Product

SORT_OPTIONS = {
    'terbaru': ('Terbaru', '-created_at'),
    'termurah': ('Harga Terendah', 'price'),
    'termahal': ('Harga Tertinggi', '-price'),
}


def gallery_list(request):
    """UC2 - menjelajahi & memfilter etalase produk (hanya yang sudah disetujui)."""
    products = Product.objects.published()

    category = request.GET.get('category', '')
    if category in dict(Product.CATEGORY_CHOICES):
        products = products.filter(category=category)
    else:
        category = ''

    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(umkm_name__icontains=query))

    sort = request.GET.get('sort', 'terbaru')
    if sort not in SORT_OPTIONS:
        sort = 'terbaru'
    products = products.order_by(SORT_OPTIONS[sort][1])

    return render(request, 'gallery/gallery_list.html', {
        'products': products,
        'categories': Product.CATEGORY_CHOICES,
        'selected_category': category,
        'query': query,
        'sort': sort,
        'sort_options': [(k, v[0]) for k, v in SORT_OPTIONS.items()],
    })


def product_detail(request, pk):
    """UC3 - detail produk. Produk non-publik hanya bisa dilihat pemilik/admin (pratinjau)."""
    product = get_object_or_404(Product, pk=pk)
    if product.status != Product.STATUS_APPROVED:
        user = request.user
        if not (user.is_authenticated and (user.is_staff or product.owner_id == user.id)):
            raise Http404
    return render(request, 'gallery/produk_detail.html', {'product': product})
