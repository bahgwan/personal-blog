from django.contrib import admin, messages
from django.conf import settings
from django.core.mail import send_mass_mail
from django.contrib.sites.models import Site
from .models import BlogPost, Category, Tag, Comment, ContactMessage, Subscriber


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at',)


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'featured', 'views', 'created_at', 'updated_at')
    list_filter = ('category', 'tags', 'featured', 'created_at', 'author')
    search_fields = ('title', 'content', 'author__username')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views', 'created_at', 'updated_at')
    filter_horizontal = ('tags',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'author', 'content')
        }),
        ('Categorization', {
            'fields': ('category', 'tags', 'featured')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Statistics', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ["email_subscribers_about_posts"]

    def email_subscribers_about_posts(self, request, queryset):
        """Admin action: email all subscribers about selected posts."""
        subscribers = list(
            Subscriber.objects.values_list("email", flat=True)
        )
        if not subscribers:
            messages.warning(request, "There are no subscribers to email.")
            return

        current_site = Site.objects.get_current()
        domain = current_site.domain

        messages_to_send = []
        for post in queryset:
            post_url = f"http://{domain}{post.get_absolute_url()}"
            subject = f"New post: {post.title}"
            body = (
                f"Hi,\n\n"
                f"A new post has been published on Personal Blog:\n\n"
                f"Title: {post.title}\n\n"
                f"Read it here: {post_url}\n\n"
                f"Thank you for subscribing!"
            )
            messages_to_send.append(
                (subject, body, settings.DEFAULT_FROM_EMAIL, subscribers)
            )

        if messages_to_send:
            send_mass_mail(messages_to_send, fail_silently=False)
            messages.success(
                request,
                f"Emailed subscribers about {queryset.count()} post(s). "
                f"Check your runserver console output (console email backend).",
            )

    email_subscribers_about_posts.short_description = (
        "Email all subscribers about selected posts"
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'post', 'approved', 'created_at')
    list_filter = ('approved', 'created_at')
    search_fields = ('name', 'email', 'message', 'post__title')
    list_editable = ('approved',)
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('post', 'name', 'email', 'message')
        }),
        ('Moderation', {
            'fields': ('approved', 'created_at')
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'read', 'created_at')
    list_filter = ('read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    list_editable = ('read',)
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Message Information', {
            'fields': ('name', 'email', 'subject', 'message')
        }),
        ('Status', {
            'fields': ('read', 'created_at')
        }),
    )


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_at')
    search_fields = ('email',)
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
