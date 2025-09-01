from django.urls import path
from .views import (
    RecipeListView, RecipeDetailView, RecipeCreateView,
    RecipeUpdateView, RecipeDeleteView, register_view, login_view
)
from django.contrib.auth.views import LogoutView

app_name = 'recipes'

urlpatterns = [
    path('', RecipeListView.as_view(), name='recipe-list'),
    path('recipe/<int:pk>/', RecipeDetailView.as_view(), name='recipe-detail'),
    path('recipe/new/', RecipeCreateView.as_view(), name='recipe-create'),
    path('recipe/<int:pk>/edit/', RecipeUpdateView.as_view(), name='recipe-edit'),
    path('recipe/<int:pk>/delete/', RecipeDeleteView.as_view(), name='recipe-delete'),

    # auth
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='recipes:recipe-list'), name='logout'),
]
