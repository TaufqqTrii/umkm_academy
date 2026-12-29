from django.contrib import admin, messages

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """UC10 - Admin memoderasi produk yang diunggah pelaku UMKM."""
    list_display = ('name', 'umkm_name', 'category', 'price', 'status', 'owner', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('name', 'umkm_name', 'description')
    list_select_related = ('owner',)
    actions = ['approve_products', 'reject_products']

    @admin.action(description='Setujui produk terpilih (tayang di etalase)')
    def approve_products(self, request, queryset):
        n = queryset.update(status=Product.STATUS_APPROVED, moderation_note='')
        self.message_user(request, f'{n} produk disetujui.', messages.SUCCESS)

    @admin.action(description='Tolak produk terpilih')
    def reject_products(self, request, queryset):
        n = queryset.update(status=Product.STATUS_REJECTED)
        self.message_user(
            request, f'{n} produk ditolak. Isi "Catatan moderasi" pada tiap produk agar pemilik tahu alasannya.',
            messages.WARNING,
        )
