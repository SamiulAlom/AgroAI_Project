from decimal import Decimal # Import Decimal
from .models import Transaction

def give_registration_bonus(user):
    """
    Gives 3.00 Taka bonus to the user and records the transaction.
    """
    # Convert float 3.00 to Decimal 3.00 to match the database field type
    bonus_amount = Decimal('3.00') 
    
    # 1. Update User Balance (Now it's Decimal + Decimal, so it works)
    user.current_balance += bonus_amount
    user.save()
    
    # 2. Create History Record
    Transaction.objects.create(
        user=user,
        amount=bonus_amount,
        transaction_type='CREDIT',
        source='REGISTRATION_BONUS',
        status='COMPLETED'
    )
    
    return bonus_amount