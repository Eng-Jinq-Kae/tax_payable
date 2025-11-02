from pathlib import Path
from configparser import ConfigParser
# Get directory of this script
base_dir = Path(__file__).parent
config = ConfigParser()
config.read(base_dir / "config.ini")
filename = base_dir / config["FilePaths"]["file_path_tax"]

print(filename.name)