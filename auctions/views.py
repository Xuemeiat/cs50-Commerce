from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from decimal import Decimal, InvalidOperation

from .models import User, Category, Listing, Bid, Comment


def index(request):
    active_listings = Listing.objects.filter(is_active=True)
    return render(request, "auctions/index.html", {
        "active_listings": active_listings
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
    
def create_listing(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        starting_bid = request.POST.get("starting_bid")
        image_url = request.POST.get ("image_url")
        category_id = request.POST.get("category")
        category = Category.objects.get(id=category_id) if category_id else None
        
        
        new_listing = Listing(
            title=title,
            description=description, 
            starting_bid=starting_bid,
            image_url=image_url,
            category=category,
            owner=request.user
        )
        new_listing.save()
        
        return redirect("index")

    else:
        categories = Category.objects.all()
        return render(request, "auctions/create.html", {
            "categories": categories
        })

def a_listing(request, listing_id):
    listing = get_object_or_404(Listing,id=listing_id)
    comments = listing.comments.order_by("-created_at")
    context = {
        "listing":listing,
        "is_owner":request.user.id == listing.owner.id,
        "highest_bid":listing.current_price(),
        "is_winner": request.user.is_authenticated and listing.winner == request.user,
        "comments": comments
    }
    

    return render(request, "auctions/listing.html", context)

@login_required
def user_watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user

    if user not in listing.watchlist.all():
        listing.watchlist.add(user)
    else:
        listing.watchlist.remove(user)
    return redirect("a_listing", listing_id=listing.id)

@login_required
def watchlist_page(request):
    user_watchlist = request.user.watched_listings.all()
    return render (request, "auctions/watchlist.html", {
        "user_watchlist": user_watchlist
    })

@login_required
def place_bid(request, listing_id):
    raw_amount = (request.POST.get("bid"))
    listing = get_object_or_404(Listing, id=listing_id)

    if not listing.is_active: 
        messages.error(request, "Auction has closed.")
        return redirect("a_listing", listing_id=listing_id)
    if not raw_amount:
        messages.error(request, "Your bid field cannot be empty.")
        return redirect("a_listing", listing_id=listing_id)
    try:
        bid_amount = Decimal(raw_amount)
    except (InvalidOperation, ValueError):
        messages.error(request, "Please enter valid number for you bid.")
        return redirect("a_listing", listing_id=listing_id)
   

    
    highest_bid = listing.current_price()
    

    if listing.bids.count() == 0:
        if bid_amount < listing.starting_bid:
            messages.error(request, "Your bid should be at least the starting bid.")
            return redirect("a_listing", listing_id = listing_id)

    else:
        if bid_amount <= highest_bid:
            messages.error(request, "Your bid should be higher than the current bid.")
            return redirect("a_listing", listing_id = listing_id)
        
    new_bid = Bid(
        bidder=request.user,
        listing=listing, 
        amount=bid_amount
    )
    new_bid.save()
    messages.success(request, "Your bid has been placed successfully.")
    return redirect("a_listing", listing_id=listing_id)

@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    if listing.owner != request.user:
        messages.error(request, "You are not allowed to use this auction.")
        return redirect("a_listing", listing_id=listing.id)
    if request.method == "POST":
        listing.is_active = False

        if listing.bids.exists():
            highest_bid = listing.bids.order_by('-amount').first()
            listing.winner = highest_bid.bidder
        listing.save()
        messages.success(request, "Auction closed successfully!")
    
    return redirect("a_listing", listing_id=listing.id)

@login_required
def post_comment(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    comment_content = (request.POST.get("content"))
    if comment_content:
        new_comment = Comment(
            listing = listing,
            commenter = request.user,
            content = comment_content
        )
    new_comment.save()
    return redirect("a_listing", listing_id=listing.id)

def categories_list(request):
    categories = Category.objects.all()
    return render(request, "auctions/categories.html", {
        "categories":categories
    })

def open_category(request, category_id):
    if category_id == 0:
        active_listings = Listing.objects.filter(category__isnull=True, is_active=True)
        category_name = "No Category"
    else:
        category=get_object_or_404(Category,id=category_id)

        active_listings = category.listing_set.filter(is_active=True)
        category_name = category.name

    return render(request, "auctions/category_listings.html", {
        "category_name":category_name,
        "active_listings":active_listings
        })





    

 



    


   
  




    
