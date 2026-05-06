"""
Database Verification Script
Checks if tables were created correctly
"""

import sqlite3

# Connect to database
conn = sqlite3.connect('instance/database.db')
cursor = conn.cursor()

print("\n" + "="*60)
print("📊 DATABASE VERIFICATION")
print("="*60)

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("\n✅ Tables created:")
for table in tables:
    print(f"   • {table[0]}")

# Check Driver table structure
print("\n📋 Driver Table Schema:")
cursor.execute("PRAGMA table_info(driver);")
columns = cursor.fetchall()
for col in columns:
    print(f"   • {col[1]} ({col[2]}){' - PRIMARY KEY' if col[5] else ''}{' - NOT NULL' if col[3] else ''}")

# Check Trip table structure
print("\n📋 Trip Table Schema:")
cursor.execute("PRAGMA table_info(trip);")
columns = cursor.fetchall()
for col in columns:
    print(f"   • {col[1]} ({col[2]}){' - PRIMARY KEY' if col[5] else ''}{' - NOT NULL' if col[3] else ''}")

# Check foreign key
cursor.execute("PRAGMA foreign_key_list(trip);")
fks = cursor.fetchall()
print("\n🔗 Foreign Keys:")
for fk in fks:
    print(f"   • {fk[3]} → {fk[2]}.{fk[4]}")

print("\n" + "="*60)
print("✅ Database verification complete!")
print("="*60 + "\n")

conn.close()
