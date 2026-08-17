# utils/helpers.py
import hashlib
import re
from datetime import datetime

def hash_password(password):
    """Hash a password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(input_password, stored_hash):
    """Verify a password against its hash"""
    input_hash = hash_password(input_password)
    result = input_hash == stored_hash
    print(f"🔐 Password verification: {result}")
    return result

# Common valid TLDs
VALID_TLDS = {
    'com', 'org', 'net', 'edu', 'gov', 'mil', 'int', 
    'io', 'co', 'uk', 'us', 'ca', 'au', 'de', 'fr', 'jp', 'cn', 'in', 'br', 'mx', 
    'it', 'nl', 'es', 'se', 'no', 'fi', 'dk', 'ch', 'at', 'be', 'pl', 'ru', 'za', 
    'kr', 'sg', 'my', 'nz', 'ie', 'pt', 'gr', 'hu', 'cz', 'ro', 'il', 'ae', 'sa', 
    'tr', 'tw', 'hk', 'ph', 'vn', 'th', 'id', 'pk', 'eg', 'ng', 'ke', 'gh', 
    'eu', 'asia', 'info', 'biz', 'mobi', 'name', 'pro', 'tel', 'tv', 'cc', 'me',
    'ai', 'dev', 'app', 'io', 'xyz', 'online', 'site', 'tech', 'store', 'blog',
    'cloud', 'digital', 'space', 'world', 'life', 'work', 'email', 'media', 'news'
}

def validate_email(email):
    """
    Validate email format with strict TLD validation.
    Returns True if email is empty or valid format.
    """
    if not email:
        return True
    
    email = email.strip()
    if not email:
        return True
    
    # Basic email pattern
    pattern = r'^[a-zA-Z0-9][a-zA-Z0-9._%+-]{0,63}@[a-zA-Z0-9-]{1,63}\.[a-zA-Z]{2,}$'
    match = re.match(pattern, email)
    
    if not match:
        print(f"📧 Email validation: '{email}' -> False (invalid format)")
        return False
    
    # Extract TLD
    parts = email.split('.')
    tld = parts[-1].lower()
    
    # Check if TLD is valid
    is_valid = tld in VALID_TLDS
    
    # Also allow 2-letter country codes (ISO 3166)
    if not is_valid and len(tld) == 2 and tld.isalpha():
        is_valid = True
    
    print(f"📧 Email validation: '{email}' -> {is_valid} (TLD: {tld})")
    return is_valid

def validate_phone(phone):
    """
    Validate phone number.
    Returns True if phone is empty or valid format.
    """
    if not phone:
        return True
    
    phone = phone.strip()
    if not phone:
        return True
    
    # Remove spaces, dashes, parentheses, dots, and plus sign
    cleaned = re.sub(r'[\s\-\(\)\.\+]', '', phone)
    
    # Check if it's numeric and has reasonable length (7-15 digits)
    is_valid = cleaned.isdigit() and 7 <= len(cleaned) <= 15
    
    print(f"📱 Phone validation: '{phone}' -> {is_valid}")
    return is_valid

def format_currency(amount):
    """Format amount as currency"""
    try:
        return f"${float(amount):,.2f}"
    except:
        return "$0.00"

def format_date(date_obj):
    """Format date for display"""
    if isinstance(date_obj, datetime):
        return date_obj.strftime("%Y-%m-%d %H:%M")
    return str(date_obj)

def get_current_timestamp():
    """Get current timestamp as string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")