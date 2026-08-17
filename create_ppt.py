# create_ppt.py
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# Create presentation
prs = Presentation()

# --- SLIDE 1: Title ---
slide = prs.slides.add_slide(prs.slide_layouts[0])
title = slide.shapes.title
subtitle = slide.placeholders[1]
title.text = "Smart Inventory Management System"
subtitle.text = "A Python & PostgreSQL Desktop Application\nPresented by: [Your Name]"

# --- SLIDE 2: Problem & Solution ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "The Problem & The Solution"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "The Problem:"
p = text_frame.add_paragraph()
p.text = "• Small businesses rely on spreadsheets, leading to errors and stockouts."
p = text_frame.add_paragraph()
p.text = "• No centralized view of sales, purchases, or customer history."
p = text_frame.add_paragraph()
p.text = "The Solution:"
p = text_frame.add_paragraph()
p.text = "• A centralized, real-time database-driven system."
p = text_frame.add_paragraph()
p.text = "• Automates stock updates and order processing."
p = text_frame.add_paragraph()
p.text = "• Provides instant business insights via dashboards and reports."

# --- SLIDE 3: Technology Stack ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Technology Stack"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Frontend GUI: CustomTkinter (Modern, clean UI)"
p = text_frame.add_paragraph()
p.text = "Backend: Python 3.11+"
p = text_frame.add_paragraph()
p.text = "Database: PostgreSQL (via psycopg2)"
p = text_frame.add_paragraph()
p.text = "Email Service: SMTP (Gmail/Outlook)"
p = text_frame.add_paragraph()
p.text = "Security: SHA-256 Password Hashing"

# --- SLIDE 4: Architecture ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "System Architecture (MVC)"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Model Layer: Handles all data logic (product.py, sale.py)"
p = text_frame.add_paragraph()
p.text = "View Layer: Handles the UI (dashboard.py, product_frame.py)"
p = text_frame.add_paragraph()
p.text = "Controller/Utils: Manages session state and business rules (session.py)"
p = text_frame.add_paragraph()
p.text = "✅ Separation of concerns makes the code maintainable and scalable."

# --- SLIDE 5: Database Schema ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Database Schema"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Core Tables:"
p = text_frame.add_paragraph()
p.text = "• Users & Roles: Authentication and permissions."
p = text_frame.add_paragraph()
p.text = "• Products & Inventory: Core catalog and real-time stock."
p = text_frame.add_paragraph()
p.text = "• Sales & Purchases: Transaction history (headers + details)."
p = text_frame.add_paragraph()
p.text = "• Suppliers & Customers: Contact and order info."
p = text_frame.add_paragraph()
p.text = "• Stock Movements: Audits every stock change (IN/OUT)."

# --- SLIDE 6: Security & Roles ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Role-Based Access Control"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Admin: Full system access (Users, Settings)."
p = text_frame.add_paragraph()
p.text = "Inventory Manager: Manage products, suppliers, purchases."
p = text_frame.add_paragraph()
p.text = "Sales Staff: Manage customers and sales."
p = text_frame.add_paragraph()
p.text = "✅ The UI automatically hides buttons and locks sections based on user role."

# --- SLIDE 7: Dashboard ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "The Dashboard (Control Center)"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Live Statistics: Total Products, Suppliers, Customers, Monthly Sales."
p = text_frame.add_paragraph()
p.text = "Visual Status: Instant view of In Stock, Low Stock, Out of Stock."
p = text_frame.add_paragraph()
p.text = "Recent Activity Feed: Timeline of recent sales, purchases, and customers."

# --- SLIDE 8: Inventory & Products ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Core Feature: Inventory Management"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Full CRUD: Create, Read, Update, and Delete products."
p = text_frame.add_paragraph()
p.text = "Duplicate Prevention: Automatically checks for existing names."
p = text_frame.add_paragraph()
p.text = "Smart Alerts: Visual low-stock indicators (Yellow/Red badges)."
p = text_frame.add_paragraph()
p.text = "Filtering: Search by name, description, or 'Low Stock Only'."

# --- SLIDE 9: Sales & Purchases ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Core Feature: Sales & Purchases"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Transaction Processing: Add multiple items to a single order."
p = text_frame.add_paragraph()
p.text = "Automatic Stock Sync: Sales deduct stock; Purchases add stock instantly."
p = text_frame.add_paragraph()
p.text = "Audit Trail: Every transaction is stored with details and timestamps."

# --- SLIDE 10: Suppliers & Customers ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Core Feature: Supplier & Customer Management"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Manage Contacts: Full CRUD for Suppliers and Customers."
p = text_frame.add_paragraph()
p.text = "Data Validation: Built-in email and phone format checking."
p = text_frame.add_paragraph()
p.text = "Export to CSV: Easily export contact lists for external use."
p = text_frame.add_paragraph()
p.text = "Cascade Deletion: Deletes all related records safely."

# --- SLIDE 11: Reports ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Core Feature: Reports & Analytics"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Report Types: Sales, Purchases, Inventory, Low Stock."
p = text_frame.add_paragraph()
p.text = "Date Filters: Quick filters (Today, Week, Month) and custom ranges."
p = text_frame.add_paragraph()
p.text = "Export Options: One-click export to .csv or .txt files."

# --- SLIDE 12: Email Notifications ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Core Feature: Automated Email Notifications"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Purchase Orders: Sent to suppliers with itemized details."
p = text_frame.add_paragraph()
p.text = "Sales Invoices: Sent to customers with their receipt."
p = text_frame.add_paragraph()
p.text = "Low Stock Alerts: Sent to admins to trigger reordering."
p = text_frame.add_paragraph()
p.text = "Test Function: Built-in tool to verify SMTP settings."

# --- SLIDE 13: Future AI ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Future AI Roadmap"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Demand Forecasting: Predict future sales using historical data."
p = text_frame.add_paragraph()
p.text = "Smart Reordering: Automatically suggest purchase orders."
p = text_frame.add_paragraph()
p.text = "Anomaly Detection: Flag unusual inventory movements."
p = text_frame.add_paragraph()
p.text = "AI Chatbot: A virtual assistant for inventory questions."

# --- SLIDE 14: Setup ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Installation & Setup"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Prerequisites: Python 3.11+, PostgreSQL."
p = text_frame.add_paragraph()
p.text = "Setup Steps:"
p = text_frame.add_paragraph()
p.text = "1. pip install customtkinter psycopg2-binary"
p = text_frame.add_paragraph()
p.text = "2. Run seed_data.sql to create the database."
p = text_frame.add_paragraph()
p.text = "3. Update config.py with your DB credentials."
p = text_frame.add_paragraph()
p.text = "Default Login: admin / admin123"

# --- SLIDE 15: Thank You ---
slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Thank You"
content = slide.placeholders[1]
text_frame = content.text_frame
text_frame.text = "Project Status: Complete, functional, and ready for deployment."
p = text_frame.add_paragraph()
p.text = "Strengths: Modern UI, Robust security, Automated workflows."
p = text_frame.add_paragraph()
p.text = "Questions & Discussion"

# Save the file
prs.save('Smart_Inventory_Presentation.pptx')
print("✅ Presentation created: Smart_Inventory_Presentation.pptx")