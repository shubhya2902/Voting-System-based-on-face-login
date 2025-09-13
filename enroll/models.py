from django.db import models

# Create your models here.
from django.db import models

# Create your models here.

class newuser(models.Model):
    Username=models.CharField(max_length=80)
    fname=models.CharField(max_length=89)
    lname=models.CharField(max_length=88)
    email=models.EmailField(max_length=90)
    pass1=models.CharField(max_length=90)
    pass2=models.CharField(max_length=90)


class student(models.Model):
    Username=models.CharField(max_length=80, null=True)
    fname=models.CharField(max_length=89,null=True)
    lname=models.CharField(max_length=88,null=True)
    email=models.EmailField(max_length=90,null=True)
    pass1=models.CharField(max_length=90,null=True)
    pass2=models.CharField(max_length=90,null=True)


class Vote(models.Model):
    user = models.IntegerField()
    election_type = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    party = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'election_type', 'area')

    def __str__(self):
        return f"{self.user.username} - {self.election_type} - {self.area} - {self.party}"


# models.py

class Election(models.Model):
    election_type = models.CharField(max_length=100, unique=True)
    areas = models.JSONField()
    parties = models.JSONField()
    is_closed = models.BooleanField(default=False)  # <-- New field
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.election_type


class Contact(models.Model):
    names = models.CharField(max_length=30)
    email = models.EmailField(max_length=50, null='True')
    phone = models.CharField(max_length=10, null='True')
    desc = models.TextField(null='True')
    var = models.TextField(null='True')
    var2 = models.TextField(null='True')