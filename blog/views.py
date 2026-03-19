from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login as auth_login
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.http import JsonResponse
from .models import BlogPost, Category, Tag, Comment, ContactMessage, Subscriber
from .forms import BlogPostForm, CommentForm, ContactForm, CustomUserCreationForm, CustomLoginForm


def landing_view(request):
    """Landing page with login form"""
    if request.method == "POST":
        login_form = CustomLoginForm(request, data=request.POST)
        if login_form.is_valid():
            user = login_form.get_user()
            remember_me = login_form.cleaned_data.get('remember_me', False)
            
            # Login the user
            auth_login(request, user)
            
            # Set session expiry based on remember_me
            if not remember_me:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)  # 2 weeks
            
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('blog:blog_home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        login_form = CustomLoginForm(request)

    context = {
        'login_form': login_form,
    }
    return render(request, "blog/landing.html", context)


def home(request):
    """Home page with featured posts and pagination"""
    posts_list = BlogPost.objects.all().order_by('-created_at')
    featured_posts = BlogPost.objects.filter(featured=True).order_by('-created_at')[:3]
    categories = Category.objects.all()[:8]
    tags = Tag.objects.all()[:15]
    
    # Pagination
    paginator = Paginator(posts_list, 6)  # 6 posts per page
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'posts': posts,
        'featured_posts': featured_posts,
        'categories': categories,
        'tags': tags,
    }
    return render(request, "blog/home.html", context)


def post_detail(request, slug):
    """Post detail page with comments"""
    post = get_object_or_404(BlogPost, slug=slug)
    
    # Increment views
    post.increment_views()
    
    # Get approved comments
    comments = post.comments.filter(approved=True)
    
    # Handle comment submission
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.save()
            messages.success(request, "Your comment has been submitted and is awaiting approval.")
            return redirect('blog:post_detail', slug=post.slug)
    else:
        comment_form = CommentForm()
    
    # Get related posts (same category)
    related_posts = BlogPost.objects.filter(category=post.category).exclude(slug=slug)[:3]
    
    # Sidebar data
    categories = Category.objects.all()[:10]
    tags = Tag.objects.all()[:15]
    
    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'related_posts': related_posts,
        'categories': categories,
        'tags': tags,
    }
    return render(request, "blog/post_detail.html", context)


def search_posts(request):
    """Search posts by title or content"""
    query = request.GET.get('q', '')
    posts_list = BlogPost.objects.none()
    
    if query:
        posts_list = BlogPost.objects.filter(
            Q(title__icontains=query) | Q(content__icontains=query)
        ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'posts': posts,
        'query': query,
    }
    return render(request, "blog/search_results.html", context)


def category_posts(request, slug):
    """Filter posts by category"""
    category = get_object_or_404(Category, slug=slug)
    posts_list = BlogPost.objects.filter(category=category).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'posts': posts,
        'category': category,
    }
    return render(request, "blog/category_posts.html", context)


def tag_posts(request, slug):
    """Filter posts by tag"""
    tag = get_object_or_404(Tag, slug=slug)
    posts_list = BlogPost.objects.filter(tags=tag).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'posts': posts,
        'tag': tag,
    }
    return render(request, "blog/tag_posts.html", context)


@login_required
def post_create(request):
    """Create a new post"""
    if request.method == "POST":
        form = BlogPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m()  # Save many-to-many relationships (tags)
            messages.success(request, "Post created successfully!")
            return redirect('blog:post_detail', slug=post.slug)
        else:
            # Form is invalid - errors will be displayed in template
            messages.error(request, "Please correct the errors below.")
    else:
        form = BlogPostForm()
    return render(request, "blog/post_form.html", {"form": form})


@login_required
def post_update(request, slug):
    """Update an existing post"""
    post = get_object_or_404(BlogPost, slug=slug)
    
    # Check if user is the author
    if post.author != request.user and not request.user.is_superuser:
        messages.error(request, "You don't have permission to edit this post.")
        return redirect('blog:post_detail', slug=post.slug)
    
    if request.method == "POST":
        form = BlogPostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('blog:post_detail', slug=post.slug)
    else:
        form = BlogPostForm(instance=post)
    return render(request, "blog/post_form.html", {"form": form, "post": post})


@login_required
def post_delete(request, slug):
    """Delete a post"""
    post = get_object_or_404(BlogPost, slug=slug)
    
    # Check if user is the author
    if post.author != request.user and not request.user.is_superuser:
        messages.error(request, "You don't have permission to delete this post.")
        return redirect('blog:post_detail', slug=post.slug)
    
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('blog:home')
    return render(request, "blog/post_confirm_delete.html", {"post": post})


def user_profile(request, username):
    """User profile page showing their posts"""
    user = get_object_or_404(User, username=username)
    posts_list = BlogPost.objects.filter(author=user).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'profile_user': user,
        'posts': posts,
    }
    return render(request, "blog/user_profile.html", context)


def contact(request):
    """Contact page with contact form"""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for your message! We'll get back to you soon.")
            return redirect('blog:contact')
    else:
        form = ContactForm()
    return render(request, "blog/contact.html", {"form": form})


# Authentication views
def login_view(request):
    """User login"""
    if request.method == "POST":
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            remember_me = form.cleaned_data.get('remember_me', False)
            
            # Login the user
            auth_login(request, user)
            
            # Set session expiry based on remember_me
            if not remember_me:
                # Session expires when browser closes
                request.session.set_expiry(0)
            else:
                # Session expires after 2 weeks
                request.session.set_expiry(1209600)  # 2 weeks in seconds
            
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('blog:blog_home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = CustomLoginForm(request)
    return render(request, "blog/login.html", {"form": form})


@login_required
def logout_view(request):
    """User logout"""
    logout(request)
    messages.info(request, "Logged out successfully!")
    return redirect('blog:home')


@login_required
def dashboard(request):
    """User dashboard showing only their posts"""
    posts_list = BlogPost.objects.filter(author=request.user).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 6)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    context = {
        'posts': posts,
    }
    return render(request, "blog/dashboard.html", context)


def subscribe_newsletter(request):
    """Handle newsletter email subscriptions from the footer."""
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        next_url = request.POST.get("next") or "blog:home"

        if not email:
            messages.error(request, "Please enter an email address to subscribe.")
        else:
            # Basic duplicate handling: don't error if already subscribed
            subscriber, created = Subscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, "Thank you for subscribing to the newsletter!")
            else:
                messages.info(request, "You are already subscribed with this email.")

        # If next is a URL path, redirect there; if it's a named URL, Django will resolve it
        try:
            return redirect(next_url)
        except Exception:
            return redirect('blog:home')

    return redirect('blog:home')
