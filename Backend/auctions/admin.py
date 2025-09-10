from django.contrib import admin
from auctions.models import User, Listing, Category, Bidding, Comment

# Register your models here.

admin.site.register(Category)  
admin.site.register(User)
admin.site.register(Listing)
admin.site.register(Bidding)
admin.site.register(Comment)