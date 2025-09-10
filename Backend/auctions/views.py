from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse
from .forms import ListingForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import User, Listing, Bidding, Comment, Category
#this is where all the back-end will be, where all the functions will be callsed


def index(request):
    #get active listings from databases
    active_listings = Listing.objects.filter(is_active = True)
    #add to pass listings to templates
    context = {
        "listings": active_listings
    }
    return render(request, "auctions/index.html", context)


def login_view(request): #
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

@login_required
def create_listing(request):
    if request.method == 'POST': #so if its a post method
        form = ListingForm(request.POST) #create a new form
        if form.is_valid(): #if its a valid form
            listing = form.save(commit = False)
            listing.creator = request.user #set whoever created it
            listing.save() #save it to the database
            return redirect('index')
        else: 
            return render(request, 'auctions/create_listing.html', {
                'form': form
            })
    else:
        form = ListingForm()
        return render(request, 'auctions/create_listing.html',{
            'form' : form
        })

#one specific listing from database and displaying
from django.shortcuts import render, get_object_or_404  # Add this import at top

# Get one specific listing from database and display it
def listing_detail(request, listing_id):
    # Get the listing with this ID, or show 404 error if it doesn't exist
    listing = get_object_or_404(Listing, id=listing_id)

    # Watchlist functionality 
    is_watching = False
    if request.user.is_authenticated:
        is_watching = request.user.watchlist.filter(id=listing_id).exists()

    # Handle POST requests
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to perform this action")
            return redirect('listing_detail', listing_id=listing_id)
        
        # Handle watchlist action
        if 'watchlist_action' in request.POST:
            if is_watching:
                request.user.watchlist.remove(listing)
                messages.success(request, "Removed from watchlist.")
            else:
                request.user.watchlist.add(listing)
                messages.success(request, "Added to watchlist.")
            return redirect('listing_detail', listing_id=listing_id)  
            
        # Handle bidding
        elif 'bid_amount' in request.POST:
            try:
                bid_amount = float(request.POST['bid_amount'])
                current_price = listing.current_price()

                if bid_amount <= current_price:
                    messages.error(request, f"Bid must be greater than ${current_price}")
                elif not listing.is_active:
                    messages.error(request, "Cannot bid on closed auction")
                else:
                    Bidding.objects.create(
                        bidder=request.user,
                        what_listing=listing,
                        amount=bid_amount
                    )
                    messages.success(request, f"Bid of ${bid_amount} placed successfully!")
                
            except ValueError:
                messages.error(request, "Please enter valid bid amount")
            
            return redirect('listing_detail', listing_id=listing_id)

        # Handle close auction
        elif 'close_auction' in request.POST:
            if request.user == listing.creator and listing.is_active:
                listing.is_active = False
                listing.save()
                messages.success(request, "Auction is closed")
            else:
                messages.error(request, 'You cannot close this auction')
            return redirect('listing_detail', listing_id=listing_id)

        # Handle comments (FIXED: moved inside POST handling)
        elif 'comment_content' in request.POST:
            comment_text = request.POST['comment_content'].strip()
            if comment_text:
                Comment.objects.create(
                    listing=listing,
                    author=request.user,
                    content=comment_text
                )
                messages.success(request, "Comment posted successfully")
            else:
                messages.error(request, "Comment can't be empty")
            return redirect('listing_detail', listing_id=listing_id)

    # Winner logic (FIXED: moved outside POST handling)
    user_won = False
    winner = None
    if not listing.is_active:
        highest_bid = listing.bids.order_by('-amount').first()
        if highest_bid:
            winner = highest_bid.bidder
            if request.user.is_authenticated and highest_bid.bidder == request.user:
                user_won = True
    
    # Get comments (FIXED: moved outside POST handling)
    comments = listing.comments.all().order_by('-timestamp')

    # Pass data to template
    context = {
        "listing": listing,
        "is_watching": is_watching,
        "user_won": user_won,
        "winner": winner,
        "comments": comments,
    }

    return render(request, "auctions/listing.html", context)

#create a new function since its a new page
@login_required #they would need to be logged in to be able to see their watchlist
def watchlist(request):
    #get the watchlist items
    watch_list = request.user.watchlist.filter(is_active = True)
    #return render request                              key      :   value
    return render(request, "auctions/watchlist.html",{'watchlist': watch_list})

#category- that shows all available categories

def categories(request):
    allcategory = Category.objects.all() #this also comes from models.py, whatever class is there
    return render(request, "auctions/categories.html", {"categories": allcategory})

def category_listings(request, category_id):
    category = Category.objects.get(id=category_id)
    listings = Listing.objects.filter(category=category, is_active=True)
    
    # DEBUG: Print some info
    print(f"Category: {category.categoryName}")
    print(f"Category ID: {category.id}")
    print(f"Active listings found: {listings.count()}")
    print("All listings in this category (including inactive):")
    all_listings = Listing.objects.filter(category=category)
    for listing in all_listings:
        print(f"  - {listing.title} (active: {listing.is_active})")
    
    return render(request, "auctions/categories_listings.html", {
        "category": category,
        "listings": listings
    })