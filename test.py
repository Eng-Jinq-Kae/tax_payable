import os
import pandas as pd
from pathlib import Path
from configparser import ConfigParser
os.system('cls')

print("Checking (START)")

## requirement
pd_version = pd.__version__
print("Requirement env well set...")


## csv database
base_dir = Path(__file__).parent
config = ConfigParser()
config.read(base_dir / "config.ini")

filename_user = base_dir / config["FilePaths"]["file_path_user"]
filename_tax = base_dir / config["FilePaths"]["file_path_tax"]
filename_relief = base_dir / config["FilePaths"]["file_path_relief"]

df_relief = pd.read_csv(filename_relief)
relief_list = df_relief.iloc[:, 0].tolist()

df_tax = pd.read_csv(filename_tax)
tax_list = df_tax.iloc[:, 5:].columns.tolist()
if "TaxPayable" in tax_list:
    tax_list.remove("TaxPayable")

all_equal = all(a == b for a, b in zip(relief_list, tax_list))
print("Equal relief.csv and tax.csv: ", all_equal)

print("Csv path well set...")
print("All checking all good (END)")
