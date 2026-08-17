# run_seed.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_connection import db

def run_seed_file():
    print("=" * 60)
    print("🌱 Running Seed Data")
    print("=" * 60)
    
    # Read the SQL file
    sql_file = "seed_data.sql"
    
    if not os.path.exists(sql_file):
        print(f"❌ File '{sql_file}' not found!")
        return
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # Split into statements, but keep DO $$ blocks intact
    statements = []
    current_statement = []
    in_dollar_quote = False
    
    for line in sql_content.split('\n'):
        line = line.strip()
        if not line:
            continue
        
        # Check for start of DO $$ block
        if line.startswith('DO $$'):
            in_dollar_quote = True
            current_statement.append(line)
            continue
        
        # Check for end of DO $$ block
        if in_dollar_quote and line.endswith('$$;'):
            current_statement.append(line)
            statements.append(' '.join(current_statement))
            current_statement = []
            in_dollar_quote = False
            continue
        
        if in_dollar_quote:
            current_statement.append(line)
            continue
        
        # Regular statements
        if line.endswith(';'):
            current_statement.append(line)
            statements.append(' '.join(current_statement))
            current_statement = []
        else:
            current_statement.append(line)
    
    # Add any remaining statement
    if current_statement:
        statements.append(' '.join(current_statement))
    
    print(f"📝 Found {len(statements)} SQL statements to execute")
    
    success_count = 0
    error_count = 0
    
    for i, statement in enumerate(statements):
        if not statement or statement.startswith('--'):
            continue
        
        try:
            # Remove trailing semicolon for DO blocks
            if statement.strip().startswith('DO $$'):
                # Execute as is
                db.cursor.execute(statement)
                db.connection.commit()
            else:
                # For regular statements, use execute_query
                db.execute_query(statement)
            
            success_count += 1
            if i % 10 == 0:
                print(f"  ✅ Executed {i+1} statements")
        except Exception as e:
            error_count += 1
            print(f"  ❌ Error in statement {i+1}: {str(e)[:100]}...")
            # Don't stop on errors, continue with next statement
    
    print("\n" + "=" * 60)
    print(f"✅ Successfully executed: {success_count} statements")
    print(f"❌ Failed: {error_count} statements")
    print("=" * 60)

if __name__ == "__main__":
    run_seed_file()