from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .models import Recipe
from .forms import RecipeForm, SearchForm, RegisterForm

# List with pagination and search (CBV)
class RecipeListView(ListView):
    model = Recipe
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'recipes'
    paginate_by = 6

    def get_queryset(self):
        qs = super().get_queryset().select_related('author','category')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(title__icontains=q) | qs.filter(ingredients__icontains=q) | qs.filter(steps__icontains=q)
        category = self.request.GET.get('category')
        if category:
            qs = qs.filter(category__name__iexact=category)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['search_form'] = SearchForm(self.request.GET or None)
        return ctx

# Recipe detail
class RecipeDetailView(DetailView):
    model = Recipe
    template_name = 'recipes/recipe_detail.html'
    context_object_name = 'recipe'

# Only recipe owner can edit/delete
class IsAuthorMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.author == self.request.user

class RecipeCreateView(LoginRequiredMixin, CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipes:recipe-list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Recipe created successfully.")
        return super().form_valid(form)

class RecipeUpdateView(LoginRequiredMixin, IsAuthorMixin, UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'

    def form_valid(self, form):
        messages.success(self.request, "Recipe updated successfully.")
        return super().form_valid(form)

class RecipeDeleteView(LoginRequiredMixin, IsAuthorMixin, DeleteView):
    model = Recipe
    template_name = 'recipes/recipe_confirm_delete.html'
    success_url = reverse_lazy('recipes:recipe-list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Recipe deleted.")
        return super().delete(request, *args, **kwargs)

# Registration view (FBV)
def register_view(request):
    if request.user.is_authenticated:
        return redirect('recipes:recipe-list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # optionally auto-login:
            login(request, user)
            messages.success(request, "Registration successful. You are now logged in.")
            return redirect('recipes:recipe-list')
    else:
        form = RegisterForm()
    return render(request, 'recipes/register.html', {'form': form})

# Login view (FBV using built-in AuthenticationForm)
def login_view(request):
    if request.user.is_authenticated:
        return redirect('recipes:recipe-list')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect('recipes:recipe-list')
    return render(request, 'recipes/login.html', {'form': form})
