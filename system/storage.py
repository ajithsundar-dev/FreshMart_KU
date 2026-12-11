"""Reads and writes the JSON data files in the data/ folder (assumption A18)."""
import json
import os


class K2703191_Storage:

    def __init__(self, data_dir):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def load(self, file_name):
        """Return the list of records in a file, or an empty list if it does not exist yet."""
        path = os.path.join(self.data_dir, file_name)
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as file:
            return json.load(file)

    def save(self, file_name, records):
        path = os.path.join(self.data_dir, file_name)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
