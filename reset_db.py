#!/usr/bin/env python3
"""
Utility script to reset the database.
Usage: python reset_db.py
"""
import database
import os

def reset_database():
    """Delete and reinitialize the database."""
    if os.path.exists(database.DB_NAME):
        os.remove(database.DB_NAME)
        print(f"✓ Deleted {database.DB_NAME}")
    
    database.init_db()
    print(f"✓ Reinitialized {database.DB_NAME}")
    print("\nDatabase is now empty and ready to use.")

if __name__ == "__main__":
    response = input(f"Are you sure you want to delete all data in {database.DB_NAME}? (yes/no): ")
    if response.lower() in ['yes', 'y']:
        reset_database()
    else:
        print("Cancelled.")
