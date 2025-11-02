import os
from function import *
from datetime import datetime
os.system('cls')


login = 1
while login == 1:
    print()
    print("#= Welcome =#")
    hotline = config['User']['Hotline']
    print(f"Hotline: {hotline}")
    alpha = 0
    hyphen = 0
    digit = 0
    ic_number = input('ID: ')
    ic_number = verify_ic_inp(alpha, hyphen, digit, ic_number)
    # ic_number = 0

    if ic_number == 1 or ic_number == 0:
        continue

    new = new_user(ic_number)

    # new = 1
    if new:
        register = 0
        y = input('Do you want to register? (y/n): ').lower()
        while y != 'y' and y!= 'n':
            register = register + 1
            if register == 3:
                error_code = "register y n ~2"
                login = customer_service(ic_number, error_code)
            print("[REMINDER] Please input y or n ONLY.\n")
            y = input('Do you want to register? (y/n): ').lower()

        if y == 'y':
            password = input('Hi new user, Please use last 4 digit as password: ')
            login = verify_user_login(ic_number, password, new)
        else:
            print('Thanks. We always welcome new member.')
            print()
            login = 1
    else:
        print(f"Hi {ic_number}")
        password = input('Passowrd: ')
        login = verify_user_login(ic_number, password, new)
# ic_number = '000111223456'


print()
tax_review = tax_reviewing(ic_number)
if tax_review == 1:
    print('Tax Review Fail, Contact Us')
    print('#= Logout =#')


print()
if tax_review == 0:
    current_year =  datetime.now().year
    y = input(f"Do you want to process your {current_year} tax record? (y/n): ").lower()
    while y != 'y' and y!= 'n':
        print("[REMINDER] Please input y or n ONLY.\n")
        y = input(f"Do you want to process your {current_year} tax record? (y/n): ").lower()

    if y == 'y':
        tax_processing(ic_number)
    else:
        print('See you again.')
        print('#= Logout =#')