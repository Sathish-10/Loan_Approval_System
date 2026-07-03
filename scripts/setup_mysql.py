#!/usr/bin/env python3
"""
MySQL Database Setup Script

This script creates the MySQL database and user for the Intelligent Loan Approval System.
Run this before starting the application.

Requirements:
- MySQL server running on localhost:3306
- MySQL root user with password (or no password)
"""

import mysql.connector
from mysql.connector import Error
import os
import sys

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "loan_approval_db")
DB_USER = os.getenv("DB_USER", "loan_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "loan_password")

# MySQL root credentials (modify if different)
MYSQL_ROOT_USER = "root"
MYSQL_ROOT_PASSWORD = None  # None uses socket authentication on Linux

print("="*70)
print("MySQL Database Setup for Intelligent Loan Approval System")
print("="*70)

def create_database_and_user():
    """Create database and user for the application"""
    try:
        # Connect as root
        print("\n1️⃣ Connecting to MySQL as root...")
        conn_params = {
            "host": DB_HOST,
            "port": DB_PORT,
            "user": MYSQL_ROOT_USER,
        }
        if MYSQL_ROOT_PASSWORD is not None:
            conn_params["password"] = MYSQL_ROOT_PASSWORD
        connection = mysql.connector.connect(**conn_params)

        if not connection.is_connected():
            print("❌ Failed to connect to MySQL")
            return False

        print("✅ Connected to MySQL successfully")
        cursor = connection.cursor()

        # Create database
        print(f"\n2️⃣ Creating database '{DB_NAME}'...")
        try:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            print(f"✅ Database '{DB_NAME}' created/verified")
        except Error as err:
            print(f"❌ Error creating database: {err}")
            return False

        # Create user
        print(f"\n3️⃣ Creating user '{DB_USER}'...")
        try:
            # Drop user if exists (for idempotency)
            cursor.execute(f"DROP USER IF EXISTS '{DB_USER}'@'%';")

            # Create new user
            cursor.execute(
                f"CREATE USER '{DB_USER}'@'%' IDENTIFIED BY '{DB_PASSWORD}';"
            )
            print(f"✅ User '{DB_USER}' created")
        except Error as err:
            print(f"❌ Error creating user: {err}")
            return False

        # Grant privileges
        print(f"\n4️⃣ Granting privileges to '{DB_USER}'...")
        try:
            cursor.execute(
                f"GRANT ALL PRIVILEGES ON {DB_NAME}.* TO '{DB_USER}'@'%';"
            )
            cursor.execute("FLUSH PRIVILEGES;")
            print(f"✅ All privileges granted to '{DB_USER}'")
        except Error as err:
            print(f"❌ Error granting privileges: {err}")
            return False

        connection.commit()
        cursor.close()
        connection.close()

        print("\n✅ Database and user setup completed successfully!")
        return True

    except Error as err:
        print(f"\n❌ MySQL Error: {err}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL server is running")
        print("2. Check if MySQL root user credentials are correct")
        print("3. Update MYSQL_ROOT_PASSWORD in this script if needed")
        return False


def create_tables():
    """Create tables in the database"""
    try:
        print("\n5️⃣ Connecting as application user...")
        connection = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )

        if not connection.is_connected():
            print("❌ Failed to connect as application user")
            return False

        print("✅ Connected as application user")
        cursor = connection.cursor()

        # Create loan_applications table
        print(f"\n6️⃣ Creating table 'loan_applications'...")
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS loan_applications (
            id VARCHAR(50) PRIMARY KEY,
            applicant_id VARCHAR(50) NOT NULL UNIQUE,
            age INT NOT NULL,
            monthly_income FLOAT NOT NULL,
            employment_type VARCHAR(50) NOT NULL,
            credit_score INT NOT NULL,
            existing_liabilities FLOAT NOT NULL,
            location VARCHAR(50) NOT NULL,
            loan_amount FLOAT NOT NULL,
            tenure_months INT NOT NULL,
            interest_rate FLOAT NOT NULL,
            application_date VARCHAR(10) NOT NULL,
            application_time VARCHAR(8) NOT NULL,
            monthly_emi FLOAT NOT NULL,
            debt_to_income_ratio FLOAT NOT NULL,
            loan_to_income_ratio FLOAT NOT NULL,
            credit_score_category VARCHAR(20) NOT NULL,
            approval_status VARCHAR(30) NOT NULL,
            approval_score FLOAT NOT NULL,
            approval_recommendation VARCHAR(200) NOT NULL,
            is_eligible TINYINT(1) NOT NULL,
            approval_confidence FLOAT NOT NULL,
            ineligibility_reasons VARCHAR(500),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

            INDEX idx_applicant_id (applicant_id),
            INDEX idx_credit_score (credit_score),
            INDEX idx_approval_status (approval_status),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """

        cursor.execute(create_table_sql)
        print("✅ Table 'loan_applications' created/verified")

        connection.commit()
        cursor.close()
        connection.close()

        print("\n✅ All tables created successfully!")
        return True

    except Error as err:
        print(f"\n❌ Error creating tables: {err}")
        return False


def test_connection():
    """Test the connection"""
    try:
        print("\n7️⃣ Testing database connection...")
        connection = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )

        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            db = cursor.fetchone()
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()

            print(f"✅ Connected to database: {db[0]}")
            print(f"✅ Tables in database: {len(tables)}")
            for table in tables:
                print(f"   • {table[0]}")

            cursor.close()
            connection.close()
            return True
        else:
            print("❌ Failed to connect to database")
            return False

    except Error as err:
        print(f"❌ Connection test failed: {err}")
        return False


if __name__ == "__main__":
    print("\n📌 Configuration:")
    print(f"   Host: {DB_HOST}")
    print(f"   Port: {DB_PORT}")
    print(f"   Database: {DB_NAME}")
    print(f"   User: {DB_USER}")

    print("\n⚠️  Make sure MySQL is running and root credentials are correct!")
    print("   If MySQL root has a password, update MYSQL_ROOT_PASSWORD in this script.\n")

    # Run setup
    if create_database_and_user():
        if create_tables():
            if test_connection():
                print("\n" + "="*70)
                print("✅ MySQL SETUP COMPLETE!")
                print("="*70)
                print("\nYour database is ready to use with the application.")
                print(f"\nConnection String: mysql+pymysql://{DB_USER}:*****@{DB_HOST}:{DB_PORT}/{DB_NAME}")
                sys.exit(0)

    print("\n" + "="*70)
    print("❌ Setup failed. Please check the errors above.")
    print("="*70)
    sys.exit(1)
