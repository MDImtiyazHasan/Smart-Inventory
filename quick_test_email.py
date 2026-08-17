# quick_test_email.py
"""
Quick email test - just sends a single test email
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.email_service import EmailService

def quick_test():
    print("📧 Quick Email Test")
    print("=" * 40)
    
    # Get recipient email
    recipient = input("📧 Enter your email address: ").strip()
    
    if not recipient:
        print("❌ No email entered")
        return
    
    print(f"\n📤 Sending test email to {recipient}...")
    
    email_service = EmailService()
    
    success = email_service.send_email(
        to_email=recipient,
        subject="✅ Test Email from Smart Inventory System",
        body=f"""Hello,

This is a test email from your Smart Inventory Management System.

✅ If you received this, your email configuration is working!

Test Time: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Regards,
Smart Inventory System
"""
    )
    
    if success:
        print("\n✅ Test email sent successfully! Check your inbox.")
        print("   (Check spam folder if you don't see it)")
    else:
        print("\n❌ Failed to send test email.")
        print("   Please check your email credentials in config.py")

if __name__ == "__main__":
    quick_test()