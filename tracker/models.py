from django.db import models
from django.contrib.auth.models import User

CATEGORY_CHOICES = [
    ("Food", "Food"),
    ("Transport", "Transport"),
    ("Bills", "Bills"),
    ("Shopping", "Shopping"),
    ("Entertainment", "Entertainment"),
    ("Education", "Education"),
    ("Healthcare", "Healthcare"),
    ("Travel", "Travel"),
    ("Gifts", "Gifts"),
    ("Utilities", "Utilities"),
    ("Insurance", "Insurance"),
    ("Investments", "Investments"),
    ("Savings", "Savings"),
    ("Other", "Other"),
    ("Salary", "Salary"),
    ("Rent", "Rent"),
]

TYPE_CHOICES = [
    ("income", "Income"),
    ("expense", "Expense"),
]

class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.CharField(max_length=255, blank=True)
    type = models.CharField(max_length=7, choices=TYPE_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]

class MonthlyBudget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    month = models.DateField(help_text="Any date within the month")
    amount = models.DecimalField(max_digits=12, decimal_places=2)

class SavingsGoal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    saved_so_far = models.DecimalField(max_digits=12, decimal_places=2, default=0)

class Category(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name