import re
import sqlite3
import hashlib
import random
import time

from getpass import getpass

DB_FILE = "bank_app.db"

def set_up():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL ,
                username TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                balance FLOAT NOT NULL,
                account_number INTEGER NOT NULL UNIQUE
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Transactions(
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_number INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                recipient_account INTEGER,
                FOREIGN KEY (account_number)
                REFERENCES Customers(account_number)
             );
        """)
        

# def account_number_generator():
#    return int(random.randint(1000000000, 9999999999))
      

def sign_up():

    while True:
        first_name = input("Enter your first name: ").strip().casefold()
        if len(first_name) < 4:
            print("First name is too short")
            continue
        if len(first_name) > 254:
            print("First name is too long")
            continue
        if not first_name.isalpha():
            print("First name can only be letters")
            continue
        if not first_name:
            print("First name is required")
            continue
        break

    while True:

        last_name = input("Enter your last name: ").strip().casefold()
        if len(last_name) < 4:
            print("Last name is too short")
            continue
        if len(last_name) > 254:
            print("Last name is too long")
            continue
        if not last_name.isalpha():
            print("Last name can only be letters")
            continue
        if not last_name:
            print("Last name is required")
            continue
        break
    
    full_name = f"{first_name}  {last_name}".title()
    

    while True:
        username = input("Enter your username: ").strip()
        if len(username) < 3 or len(username) > 20:
            print("length can only be between 3 and 20")
        if not re.fullmatch(r"[a-z0-9_]+", username):
            print("Username must contain numbers,letters and special characters")
            continue
        if not username:
            print("Username is required")
            continue
        break


    while True:
        try:
            initial_deposit = float(input("Enter your initial deposit: "))
            if initial_deposit < 2000:
                print("Initial deposit cannot be less than 2000")
                continue
        except ValueError:
            print("Initial deposit must be a number.")
            continue
        else:
            break

    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    while True:
        email = input("Enter your email address: ").strip()
        if not email:
            print("Email address is required")
            continue
        
        if not re.match(email_pattern, email):
            print("Email address is invalid")
            continue
        break

    password_pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=\[\]{};':\"|,.<>/?]).{8,}$"

    while True:
        password = getpass("Create your password with at least 1 capital letter,number & special character: ").strip()
        if not password:
            print("Password is required")
            continue

        if not re.fullmatch(password_pattern, password):
            print("Password is invalid")
            continue

        confirm_password = getpass("Confirm your password: ").strip()
        if not confirm_password:
            print("Confirm Password is required")
            continue

        if password != confirm_password:
            print("Passwords don't match")
            continue
        break

    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    account_number = int(random.randint(1000000000, 9999999999))
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO Customers (full_name, email, username, password, account_number, balance) VALUES (?, ?, ?, ?, ?, ?)
            """, (full_name, email, username, hashed_password, account_number, initial_deposit))
        except sqlite3.IntegrityError as e:
            e = str(e)
            if "username" in e:
                print(f"Username already exists: {e}")
            if "email" in e:
                print(f"Email already exists: {e}")
        else:
            print(f"Sign up successful 🥳.Dear, {full_name}, Your account number is {account_number}")
            time.sleep(2)
            log_in()
            


def log_in():
    while True:
        username = input("Enter your username to log in: ").strip()
        if not username:
            print("username is required")
            continue
        break

    while True:
        password = getpass("Enter your password: ").strip()
        if not password:
            print("Password is required")
            continue
        break

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        Customer = cursor.execute("SELECT id, account_number FROM Customers WHERE username = ? AND password = ?", (username, hashed_password)).fetchone()
        if Customer is None:
            print("Invalid username or password")
        else:
            print("Logged in successfully 🙌")
            time.sleep(2)
            banking_operations(Customer)

def account_check(customer):
    user_id, account_number = customer
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Customers WHERE account_number = ?", (account_number,))
        return cursor.fetchone() is not None
        

def deposit(customer):
    user_id, account_number = customer
    while True:
        try:
            amount = float(input("Enter the amount you want to deposit: "))
            if amount <= 0:
             print("Invalid amount, amount must be a positive number.")
            else:
                break
        except ValueError:
            print("Invalid amount. Enter a valid number.")
            continue
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE Customers SET balance = balance + ? WHERE id = ?",(amount, user_id))
        cursor.execute("INSERT INTO transactions (account_number, amount, recipient_account) VALUES (?, ?, ?)", (account_number, amount, None))
        time.sleep(3)
        print("Deposit Successful")    
          

def withdrawal(customer):
    user_id, account_number = customer

    while True:
        try:
            amount = float(input("Enter the amount to withdraw: "))
            if amount <= 0:
                print("Invalid amount, amount must be a positive number.")
            else:
                break
        except ValueError:
            print("Invalid amount, amount must be a number.")

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM Customers WHERE account_number =?",(account_number,))
        balance = cursor.fetchone()[0]
        if balance >= amount:
            cursor.execute("UPDATE Customers SET balance = balance - ? WHERE account_number = ?",(amount, account_number))
            cursor.execute("INSERT INTO transactions (account_number, amount, recipient_account) VALUES (?,?,?)",(account_number,amount,None))
            print("Withdrawal successful")
            time.sleep(3)
        else:
            print("Insufficient balance")
            time.sleep(2)

def transfer(customer):
    user_id, account_number = customer

    recipient_account = input("Enter the recipient account number: ")
    if recipient_account == account_number:
        print("You cannot transfer to yourself, you can only deposit.")
        time.sleep(2)
        return
    
    if account_check(customer):
        while True:
            try:
                amount = float(input("Enter the amount to transfer: "))
                if amount <= 0:
                    print("Invalid amount")
                else:
                    break
            except ValueError:
                print("Invalid amount. Enter a number")
            
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT balance FROM Customers WHERE account_number = ?", (account_number,))
            balance = cursor.fetchone()[0]
            if balance >= amount:
                cursor.execute("UPDATE Customers SET balance = balance - ? WHERE account_number =?", (amount, account_number))
                cursor.execute("UPDATE Customers SET balance = balance + ? WHERE account_number = ?", (amount, recipient_account))
                cursor.execute("INSERT INTO transactions (account_number, amount, recipient_account) VALUES (?,?,?)", (account_number,amount,recipient_account))
                print("Transfer successful")
                time.sleep(2)
            else:
                print("Insufficient balance")
                time.sleep(2)
    else:
        print("Recipient account does not exist")

def balance_check(customer):
    user_id, account_number = customer

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM Customers WHERE account_number = ?",(account_number,))
        balance = cursor.fetchone()
        print(f"Your current balance is {balance}")
        time.sleep(3)

def transaction_history(customer):
    user_id, account_number = customer

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Transactions WHERE account_number = ?",(account_number,))
        transactions = cursor.fetchall()
        for transaction in transactions:
            print(f"Amount:{transaction[2]} \n Recipient Account:{transaction[3]}")
            time.sleep(2)




def banking_operations(customer):
    menu = """
    What would you like to do?
    1. Deposit
    2. Withdraw
    3. Transfer
    4. Check Balance
    5. View transaction history
    6. Log out
    """


    while True:
        print(menu)
        choice = input("Choose an option from the menu above: ").strip()

        if choice == "1":
            deposit(customer)
            print("\n Processing...")
            time.sleep(2)
        elif choice == "2":
            withdrawal(customer)
            print("\n Processing...")
            time.sleep(2)
        elif choice == "3":
            transfer(customer)
            print("\n Processing...")
            time.sleep(2)
        elif choice == "4":
            balance_check(customer)
            print("\n Processing...")
            time.sleep(2)
        elif choice == "5":
            transaction_history(customer)
            print("\n Processing...")
            time.sleep(2)
        elif choice == "6":
            print("Logging out...")
            time.sleep(2)
            break
        else:
            print("Invalid choice")


set_up()

menu = """
Welcome to Python Bank
1. Sign Up
2. Log In
3. Quit
"""

while True:
    print(menu)
    choice = input("Choose an option from the menu above: ").strip()

    if choice == "1":
        sign_up()
    elif choice == "2":
        log_in()
    elif choice == "3":
        print("Goodbye 👋")
        break
    else:
        print("Invalid choice")
        # continue