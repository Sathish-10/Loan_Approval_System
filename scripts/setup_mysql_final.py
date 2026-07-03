#!/usr/bin/env python3
"""
MySQL Database Setup Script (using Debian maintenance user)

This script creates the MySQL database and user for the Intelligent Loan Approval System.
"""

import subprocess
import os
import sys

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "loan_approval_db")
DB_USER = os.getenv("DB_USER", "loan_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "loan_password")

# Debian maintenance user credentials
DEBIAN_USER = "debian-sys-maint"
DEBIAN_PASSWORD = "yqMHlr9dmcodx0Dj"

print("="*70)
print("MySQL Database Setup for Intelligent Loan Approval System")
print("="*70)

def run_mysql_command(sql_command, use_debian=True):
    """Execute a MySQL command"""
    try:
        if use_debian:
            cmd = f'mysql -h {DB_HOST} -u {DEBIAN_USER} -p{DEBIAN_PASSWORD} -e "{sql_command}"'
        else:
            cmd = f'mysql -h {DB_HOST} -u {DB_USER} -p{DB_PASSWORD} -e "{sql_command}"'

        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"❌ Error: {result.stderr}")
            return False

        if result.stdout:
            print(result.stdout)

        return True
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False


def setup_database():
    """Setup database, user, and tables"""

    print("\n📌 Configuration:")
    print(f"   Host: {DB_HOST}")
    print(f"   Port: {DB_PORT}")
    print(f"   Database: {DB_NAME}")
    print(f"   User: {DB_USER}")

    # Step 1: Create database
    print("\n1️⃣ Creating database...")
    sql = f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    if not run_mysql_command(sql):
        return False
    print(f"✅ Database '{DB_NAME}' created/verified")

    # Step 2: Create user
    print(f"\n2️⃣ Creating user '{DB_USER}'...")
    sql = f"DROP USER IF EXISTS '{DB_USER}'@'%'; CREATE USER '{DB_USER}'@'%' IDENTIFIED BY '{DB_PASSWORD}';"
    if not run_mysql_command(sql):
        return False
    print(f"✅ User '{DB_USER}' created")

    # Step 3: Grant privileges
    print(f"\n3️⃣ Granting privileges...")
    sql = f"GRANT ALL PRIVILEGES ON {DB_NAME}.* TO '{DB_USER}'@'%'; FLUSH PRIVILEGES;"
    if not run_mysql_command(sql):
        return False
    print(f"✅ All privileges granted to '{DB_USER}'")

    # Step 4: Create tables
    print(f"\n4️⃣ Creating table 'loan_applications'...")

    create_table_sql = f"""
    USE {DB_NAME};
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

    if not run_mysql_command(create_table_sql):
        return False
    print("✅ Table 'loan_applications' created/verified")

    # Step 5: Test connection as application user
    print(f"\n5️⃣ Testing database connection as application user...")
    test_sql = f"SELECT DATABASE(); SHOW TABLES FROM {DB_NAME};"

    try:
        cmd = f'mysql -h {DB_HOST} -u {DB_USER} -p{DB_PASSWORD} {DB_NAME} -e "{test_sql}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"❌ Connection test failed: {result.stderr}")
            return False

        print(result.stdout)
        print("✅ Database connection successful!")
        return True

    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False


if __name__ == "__main__":
    if setup_database():
        print("\n" + "="*70)
        print("✅ MySQL SETUP COMPLETE!")
        print("="*70)
        print("\nYour database is ready to use with the application.")
        print(f"Connection String: mysql+pymysql://{DB_USER}:****@{DB_HOST}:{DB_PORT}/{DB_NAME}")
        print(f"\nYou can now use the Intelligent Loan Approval System!")
        sys.exit(0)
    else:
        print("\n" + "="*70)
        print("❌ Setup failed. Please check the errors above.")
        print("="*70)
        sys.exit(1)
