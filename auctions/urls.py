from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create_listing, name="create"),
    path("listing/<int:listing_id>/", views.a_listing, name="a_listing"),
    path("watchlist/<int:listing_id>/", views.user_watchlist, name="user_watchlist"),
    path("watchlist/", views.watchlist_page, name="watchlist_page"),
    path("listing/<int:listing_id>/bid", views.place_bid, name="place_bid"), 
    path("listing/<int:listing_id>/close/", views.close_auction, name="close_auction"),
    path("listing/<int:listing_id>/comment", views.post_comment, name="post_comment"),
    path("categories/",views.categories_list, name="categories_list"),
    path("categories/<int:category_id>/",views.open_category, name="open_category")

]
