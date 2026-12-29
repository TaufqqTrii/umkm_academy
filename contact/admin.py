from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subjek', 'nama', 'jenis', 'email', 'created_at', 'is_read')
    list_filter = ('jenis', 'is_read', 'created_at')
    search_fields = ('subjek', 'nama', 'email', 'pesan')
    readonly_fields = ('created_at', 'user')
    actions = ['mark_read', 'mark_unread']

    @admin.action(description='Tandai sudah dibaca')
    def mark_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description='Tandai belum dibaca')
    def mark_unread(self, request, queryset):
        queryset.update(is_read=False)
