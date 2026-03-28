from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Profile, Post, Comment, Like, Follow
from .forms import PostForm, CommentForm


def home(request):
    posts = Post.objects.all().order_by('-created_at')

    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            new_post = form.save(commit=False)
            new_post.author = request.user
            new_post.save()
            return redirect('home')
    else:
        form = PostForm()

    return render(request, 'core/home.html', {'posts': posts, 'form': form})


def profile(request, username):
    user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=user)
    posts = Post.objects.filter(author=user).order_by('-created_at')

    following = Follow.objects.filter(
        follower=request.user,
        following=user
    ).exists() if request.user.is_authenticated else False

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = Post.objects.get(id=request.POST.get('post_id'))
            comment.save()
            return redirect('profile', username=username)
    else:
        form = CommentForm()

    return render(request, 'core/profile.html', {
        'profile': profile,
        'posts': posts,
        'following': following,
        'form': form
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('home')

    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')