#where data will be stored
class Relation:
    def __init__(self, name, schema, rows):
        self.name = name
        self.schema = schema  #column names
        self.rows = rows      #column values

    def __str__(self):
        return f"{self.name} ({', '.join(self.schema)}) = {{\n" + "\n".join(str(row) for row in self.rows) + "\n}}"

    def get_columns(self):
        return {col: [row.get(col) for row in self.rows] for col in self.schema}