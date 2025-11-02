import os
import pandas as pd
from datetime import datetime
from io import StringIO

from pathlib import Path
from configparser import ConfigParser
# Get directory of this script
base_dir = Path(__file__).parent
config = ConfigParser()
config.read(base_dir / "config.ini")

def verify_ic_inp(alpha, hyphen, digit, ic_number):
    if not ic_number.isdigit():
        while not ic_number.isdigit():
            alpha = alpha + 1
            if alpha == 3:
                error_code = "alphabet in IC ~2"
                user_ic_inp = customer_service(ic_number, error_code)
                return user_ic_inp
            ic_number = input('[REMINDER] IC must contain digits only, no alphabets: ')

    if "-" in ic_number:
        while "-" in ic_number:
            hyphen = hyphen + 1
            if hyphen == 3:
                error_code = "input with hyphen ~2"
                user_ic_inp = customer_service(ic_number, error_code)
                return user_ic_inp
            ic_number = input('[REMINDER] Please login with your 12-digit IC without '"-"' (hyphen): ')

    if len(ic_number) != 12:
        while len(ic_number) != 12:
            digit = digit + 1
            if digit == 3:
                error_code = "digit more than 12 ~2"
                user_ic_inp = customer_service(ic_number, error_code)
                return user_ic_inp
            ic_number = input('[REMINDER] Please login with your IC with 12 digits ONLY: ')
    
    return ic_number

def new_user(ic_number):
    filename = base_dir / config["FilePaths"]["file_path_user"]
    create_file(filename)
    df = read_from_csv(filename)
    ic_number_enc = encoding_ic(ic_number)
    df_id = df['ID']
    if ic_number_enc not in df_id.values:
        print("\n#= Register =#.")
        return 1
    else:
        return 0
        

def verify_user_login(ic_number, password, new):
    new_pw = 0
    old_pw = 0
    ic_last_4 = ic_number[-4:]
    # print (ic_number[-4:])
    while password != ic_last_4:
        if new:
            print("Please input correct last 4 IC digit.")
            password = input('[REMINDER] Last 4 digit of IC as Password: ')
            new_pw = new_pw + 1
            if new_pw == 3:
                error_code = "new user wrong password ~2"
                user_login = customer_service(ic_number, error_code)
                return user_login
        else:
            print("Wrong password.")
            password = input('[Try Again] Passowrd: ')
            old_pw = old_pw + 1
            if old_pw == 3:
                error_code = "old user wrong password ~2"
                user_login = customer_service(ic_number, error_code)
                return user_login
    
    if new and password == ic_last_4:
        save_user_to_csv(ic_number, password) 

    print("\n#= Login successfully. =#")
    
    return 0

def verify_input_number(input_question, input_type):
    while True:
        input_number_user = input(input_question).strip()
        try:
            if input_type == 'float':
                input_number_user = float(input_number_user)
            if input_type == 'int':
                input_number_user = int(input_number_user)
            break
        except ValueError:
            print("\nInvalid input. Please enter a number only (e.g., 60).")
    return input_number_user


def show_tax_relief(df_tax_relief):
    df_tax_relief_show = df_tax_relief[['ReliefCategory', 'Amount (RM)']] # n row, index 0
    df_to_display = df_tax_relief_show.copy()
    df_to_display.index = range(1, len(df_to_display) + 1) # n row, index 1
    return df_to_display


def tax_reviewing(ic_number):
    print("#= History Review =#")
    ic_number = encoding_ic(ic_number)
    filename = base_dir / config["FilePaths"]["file_path_tax"]
    create_file(filename)
    df_tax = read_from_csv(filename)
    df_tax_user = df_tax[df_tax['ID'] == ic_number]
    if len(df_tax_user) == 0:
        print('[WARNING] User not found.')
        error_code = 'User registered not found ~4'
        active = customer_service(ic_number, error_code)
        return active
    else:
        df_hist = df_tax_user[['Year','Submit','Payment']].sort_values(by='Year', ascending=False).head(3)
        current_year =  datetime.now().year
        last_active_year = df_hist['Year'].max()

        if current_year - last_active_year > 3:
            print("#= Latest record =#")
            print('[WARNING] No active record for last 3 years.')
            print(df_hist.to_string(index=False))
            error_code = 'No record 3 years ~2'
            active = customer_service(ic_number, error_code)
        else:
            print("#= Last 3 years record found =#")
            print(df_hist.to_string(index=False))
        
            # view_record
            view_record = 1
            while view_record == 1:
                view_record = (input(f"\nWant to review full record? (y/n): ")).lower()

                while view_record != 'y' and view_record != 'n':
                    print("[REMINDER] Please input y or n ONLY.\n")
                    view_record = (input(f"\nWant to review full record? (y/n): ")).lower()
                
                if view_record == 'y':
                    # target_year = int(input('Year to view: '))
                    input_question = "Year to view: "
                    input_type = 'int'
                    target_year = verify_input_number(input_question, input_type)
                    df_current = df_tax_user[df_tax_user['Year'] == target_year]
                    if len(df_current) == 0:
                        print(f"No Record in year {target_year}")
                    else:
                        status = df_current['Submit'].iloc[0]
                        if status == 'Incomplete':
                            print(f"Status Incomplete in year {target_year}. Record missing.")
                        else:
                            df_current_subset = df_current.iloc[:, 4:]
                            df_melted = df_current_subset.melt(var_name='ReliefCategory', value_name='Amount (RM)')
                            print(df_melted.to_string(index=False))
                    view_record = 1
                else:
                    view_record = 0

        return 0

    
def tax_processing(ic_number):
    current_year =  datetime.now().year
    print(f"Only allowed add/edit record of year {current_year}")

    filename = base_dir / config["FilePaths"]["file_path_tax"]
    create_file(filename)
    df_tax = read_from_csv(filename)
    ic_number = encoding_ic(ic_number)
    df_tax_user = df_tax[df_tax['ID'] == ic_number]
    df_current = df_tax_user[df_tax_user['Year'] == current_year]
    status = df_current['Submit'].iloc[0]

    filename = base_dir / config["FilePaths"]["file_path_relief"]
    create_file(filename)
    df_tax_relief = read_from_csv(filename)
    total = len(df_tax_relief)

    if status == 'Incomplete':
        # add
        print('#= Status Incomplete, add record =#')

        # annual_income = float(input("Annual Income (RM): "))
        input_question = "Annual Income (RM): "
        input_type = 'float'
        annual_income = verify_input_number(input_question, input_type)

        print("\n#= Insert your tax relief category, put 0 if None =#")
        df_tax_relief['Amount (RM)'] = ""
        for index, row in df_tax_relief.iterrows():
            index = index + 1
            print(f"{index}/{total} \t {row['ReliefCategory']}")
            # amount = 2
            # amount_input = input('Amount (RM): ')
            # if amount_input.strip() == '':
            #     amount = 0.0
            # else:
            #     amount = float(amount_input)
            input_question = "Amount (RM): "
            input_type = 'int'
            amount = verify_input_number(input_question, input_type)
                
            df_tax_relief.loc[index - 1, 'Amount (RM)'] = amount
            print()
        df_to_display = show_tax_relief(df_tax_relief)
        print("Annual Income (RM):", annual_income)
        print(df_to_display.to_string(index=True))
    else:
        # edit
        print('#= Status Complete, edit record =#')
        df_current_subset = df_current.iloc[:, 5:-1] # n column, index 0
        df_melted = df_current_subset.melt(var_name='ReliefCategory', value_name='Amount (RM)') # n row, index 0
        df_joined = pd.merge(df_melted, df_tax_relief, on='ReliefCategory')
        df_tax_relief = df_joined
        df_to_display = show_tax_relief(df_tax_relief)
        annual_income = df_current['AnnualIncome'].iloc[0]
        print("Annual Income (RM):", annual_income)
        print(df_to_display.to_string(index=True))
        

    # change salary
    changes = 1
    while changes == 1:
        changes = input("Any changes in salary? (y/n): ").lower()
        while changes != 'y' and changes != 'n':
            print("[REMINDER] Please input y or n ONLY.\n")
            changes = input("Any changes in salary? (y/n): ").lower()
        if changes == 'y':

            # annual_income = float(input("Annual Income (RM): "))
            input_question = "Annual Income (RM), -1 if want to remain: "
            input_type = 'float'
            current_income = annual_income
            annual_income = verify_input_number(input_question, input_type)

            if annual_income == -1:
                annual_income = current_income
                print("Annual Income (RM):", annual_income)
                print(df_to_display.to_string(index=True))
            else:
                print("\n...Updating salary...")
                print("Annual Income (RM):", annual_income)
                print(df_to_display.to_string(index=True))
                print("Done updated salary")
                print()

            changes = 1

        else:
            changes == 'n'
            changes = 0
    
    # change relief
    changes = 1
    while changes == 1:
        changes = input("Any changes in relief category? Press n to save and close. (y/n): ").lower()
        while changes != 'y' and changes != 'n':
            print("[REMINDER] Please input y or n ONLY.\n")
            changes = input("Any changes in relief category? (y/n): ").lower()
        if changes == 'y':
            # update_row = int(input('Row to update: '))
            input_question = "Row to update: "
            input_type = 'int'
            update_row = verify_input_number(input_question, input_type)
            update_row = update_row - 1
            max_row = len(df_tax_relief)
            while update_row > max_row or update_row < 0:
                print (f"\nNumber of rows more than row avaibale (1~{max_row}).")
                df_to_display = show_tax_relief(df_tax_relief)
                print(df_to_display.to_string(index=True))
                # update_row = int(input('Row to update: '))
                input_question = "Row to update: "
                input_type = 'int'
                update_row = verify_input_number(input_question, input_type)
                update_row = update_row - 1
            # update_amount = float(input('Amount to update (RM): '))
            input_question = "Amount to update (RM), -1 if want to remain: "
            input_type = 'float'
            current_amount = df_tax_relief.loc[update_row, 'Amount (RM)'].item()
            update_amount = verify_input_number(input_question, input_type)

            if update_amount == -1:
                update_amount = current_amount
                df_to_display = show_tax_relief(df_tax_relief)
                print("Annual Income (RM):", annual_income)
                print(df_to_display.to_string(index=True))
                print()
            else:
                df_tax_relief.loc[update_row, 'Amount (RM)'] = update_amount
                df_to_display = show_tax_relief(df_tax_relief)
                print("\n...Updating tax relief...")
                print("Annual Income (RM):", annual_income)
                print(df_to_display.to_string(index=True))
                print("Done updated ReliefCategory")
                print()

            changes = 1

        else:
            changes == 'n'
            changes = 0
    
    total_payable = calculate_tax(annual_income, df_tax_relief)

    save_tax_to_csv(ic_number, annual_income, df_tax_relief, total_payable)

    print(f"#= Closing...Your latest total payable is: RM {total_payable:.2f} =#")

def calculate_tax(annual_income, df_tax_relief):
    df_tax_relief['Amount (RM)'] = df_tax_relief[['Amount (RM)', 'Limit']].min(axis=1)
    total_deductions = df_tax_relief['Amount (RM)'].sum()
    total_payable = annual_income - total_deductions
    if total_payable < 0:
        total_payable = 0
    return total_payable

def save_user_to_csv(ic_number, password):
    ic_number_enc = encoding_ic(ic_number)
    ID = ic_number_enc
    Password = password
    Year = datetime.now().year
    Submit = 'Incomplete'
    Payment = 'Incomplete'

    df_user = pd.DataFrame({
        'ID': [ID],
        'Password': [Password]
    })

    df_tax = pd.DataFrame({
        'ID': [ID],
        'Year': [Year],
        'Submit': [Submit],
        'Payment': [Payment]
    })

    filename = base_dir / config["FilePaths"]["file_path_user"]
    create_file(filename)
    if os.path.exists(filename):
        print("...Saving user into CSV...")
        df_user.to_csv(filename, mode='a', header=False, index=False)
        print("...Done save user into CSV...")
    else:
        print("...Saving user into CSV...")
        df_user.to_csv(filename, index=False)
        print("...Done save user into CSV...")

    filename = base_dir / config["FilePaths"]["file_path_tax"]
    create_file(filename)
    if os.path.exists(filename):
        print("...Saving new tax user into CSV...")
        df_tax.to_csv(filename, mode='a', header=False, index=False)
        print("...Done save new tax user into CSV...")
    else:
        print("...Saving new tax user into CSV...")
        df_tax.to_csv(filename, index=False)
        print("...Done save new tax user into CSV...")

    return None

def save_tax_to_csv(ic_number, annual_income, df_tax_relief, total_payable):
    df_tax_relief = pd.DataFrame([df_tax_relief['Amount (RM)'].values], columns=df_tax_relief['ReliefCategory'].values)
    df_tax_relief['AnnualIncome'] = annual_income
    df_tax_relief['Submit'] = 'Completed'
    df_tax_relief['TaxPayable'] = total_payable
    ic_number = encoding_ic(ic_number)
    current_year =  datetime.now().year
    filename = base_dir / config["FilePaths"]["file_path_tax"]
    create_file(filename)
    df_tax = read_from_csv(filename)
    mask = (df_tax['ID'] == ic_number) & (df_tax['Year'] == current_year)
    if mask.any():
        print("...Saving tax into CSV...")
        # Update existing row
        columns = [
            'Submit', 'AnnualIncome','Individual Tax Relief','Disabled Individuals','Education Fee Relief','Lifestyle Relief','Sport Equipment',
            'Housing Loan','Spouse Relief','Disabled Spouse','Medical Expenses','Basic Supporting Equipment',
            'EPF','Child Relief','Disabled Child','Kindergarten Fees','Breastfeeding Equipment','SSPN Savings Scheme', 'TaxPayable'
        ]
        df_tax.loc[mask, columns] = df_tax_relief[columns].values
        df_tax.to_csv(filename, index=False)
        print("...Done save tax into CSV...")
    else:
        print("No match")

def read_from_csv(filename):
    df = pd.read_csv(filename)
    return df

def customer_service(ic_number, error_code):
    if '[' not in ic_number:
        ic_number = encoding_ic(ic_number)
    hotline = config['User']['Hotline']
    print(f"Good day, Seems you need help, Please contact {hotline}.")
    print()
    return 1

def encoding_ic(ic_number):
    if '[' not in ic_number:
        ic_number = "[" + str(ic_number) + "]"
    return ic_number

def create_file(filename):
    filename.parent.mkdir(parents=True, exist_ok=True)

    if filename.name.lower() == "user.csv" and not filename.exists():
        df = pd.DataFrame(columns=["ID", "Password"])
        df.to_csv(filename, index=False)
    
    if filename.name.lower() == "relief.csv" and not filename.exists():
        data = """ReliefCategory,Limit
            Individual Tax Relief,9000
            Disabled Individuals,7000
            Education Fee Relief,7000
            Lifestyle Relief,2500
            Sport Equipment,1000
            Housing Loan,1000
            Spouse Relief,4000
            Disabled Spouse,6000
            Medical Expenses,8000
            Basic Supporting Equipment,6000
            EPF,3000
            Child Relief,2000
            Disabled Child,6000
            Kindergarten Fees,3000
            Breastfeeding Equipment,1000
            SSPN Savings Scheme,8000
            """
        df = pd.read_csv(StringIO(data))
        df.to_csv(filename, index=False)
    
    if filename.name.lower() == "tax.csv" and not filename.exists():
        df = pd.DataFrame(columns=[
            "ID",
            "Year",
            "Submit",
            "Payment",
            "AnnualIncome",
            "Individual Tax Relief",
            "Disabled Individuals",
            "Education Fee Relief",
            "Lifestyle Relief",
            "Sport Equipment",
            "Housing Loan",
            "Spouse Relief",
            "Disabled Spouse",
            "Medical Expenses",
            "Basic Supporting Equipment",
            "EPF",
            "Child Relief",
            "Disabled Child",
            "Kindergarten Fees",
            "Breastfeeding Equipment",
            "SSPN Savings Scheme",
            "TaxPayable"
            ])
        df.to_csv(filename, index=False)
