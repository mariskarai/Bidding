from django.contrib.auth.models import AbstractUser
from django.db import models
#this is where we will have to store all the data, 
#has a user class and need to add additional models to represent aution listings, bids, comments
#when you change something, run in python manage.py make migrations
#python manage.py migrate

class User(AbstractUser):
    watchlist = models.ManyToManyField('Listing', blank = True, related_name = "watchers")

class Category(models.Model):
    categoryName = models.CharField(max_length=50)
    
    def __str__(self):
        return self.categoryName

class Listing(models.Model): #will have title, description, price,
    title = models.CharField(max_length = 60)
    description = models.TextField()
    starting_price = models.DecimalField(max_digits = 10, decimal_places =2)
    creator = models.ForeignKey(User, on_delete= models.CASCADE)
    image= models.URLField(blank= True, null = True)
    is_active = models.BooleanField(default = True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return self.title

    def current_price(self): #updates the bid by the amount that was placed
        latest_bid = self.bids.order_by('-amount').first()  
        if latest_bid:
            return latest_bid.amount
        return self.starting_price


class Bidding(models.Model):
    #each bid has one bidder, can access users bid with user.bids.all
    bidder = models.ForeignKey(User, on_delete= models.CASCADE, related_name = "bids")
    #links to the listing, related name= access this relationship
    what_listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name= "bids")
    amount = models.DecimalField(max_digits = 10 , decimal_places = 2)
    timestamp = models.DateTimeField(auto_now_add = True)

    def __str__(self):
        return f"{self.bidder.username} bid ${self.amount} on {self.what_listing}"

class Comment(models.Model): #comments made on auction listings
    content = models.TextField()
    author = models.ForeignKey(User, on_delete = models.CASCADE, related_name = "comments")
    listing = models.ForeignKey(Listing, on_delete = models.CASCADE, related_name= "comments" )
    timestamp = models.DateTimeField(auto_now_add = True)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.listing.title}"








