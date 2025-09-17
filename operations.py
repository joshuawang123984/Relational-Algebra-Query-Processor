from relation import Relation
import re

class Operations:
    def __init__(self):
        pass
    @staticmethod
    def select(rel, cond_str):
        #had to put >= and <= first bcs > and < subset them rspectivly
        col, op, val = re.split(r'\s*(>=|<=|=|>|<)\s*', cond_str)
        filtered_rows = []
        for row in rel.rows:
            row_val = row.get(col)

            if op == '>=' and row_val >= val:
                filtered_rows.append(row)
            elif op == '<=' and row_val <= val:
                filtered_rows.append(row)
            if op == '>' and row_val > val:  
                filtered_rows.append(row)
            elif op == '<' and row_val < val:
                filtered_rows.append(row)
            elif op == '=' and row_val == val:
                filtered_rows.append(row)
                
        return Relation(f"{rel.name}_filtered", rel.schema, filtered_rows)
        
    @staticmethod
    def project(rel, cols_str):
        # Parse columns: e.g., "EID,Name" into list ['EID', 'Name']
        cols = [col.strip() for col in cols_str.split(',')]
        # Validate columns
        invalid_cols = [col for col in cols if col not in rel.schema]
        if invalid_cols:
            raise ValueError(f"Invalid columns: {invalid_cols}")
        
        # Create new rows with only specified columns
        new_rows = [{col: row[col] for col in cols} for row in rel.rows]
        return Relation(f"{rel.name}_projected", cols, new_rows)
    @staticmethod
    def join(rel1, rel2, cond_str):
        # Parse join condition: e.g., "R.A = S.B" into (col1, col2)
        match = re.match(r'(\w+)\.(\w+)\s*=\s*(\w+)\.(\w+)', cond_str.strip())
        if not match:
            raise ValueError(f"Invalid join condition: {cond_str}")
        rel1_name, col1, rel2_name, col2 = match.groups()
        
        # Validate column names
        if col1 not in rel1.schema or col2 not in rel2.schema:
            raise ValueError(f"Invalid columns in join: {col1}, {col2}")
        
        # Combine schemas
        new_schema = rel1.schema + [col for col in rel2.schema if col not in rel1.schema]
        new_rows = []
        
        # Perform join
        for row1 in rel1.rows:
            for row2 in rel2.rows:
                if row1[col1] == row2[col2]:
                    # Merge rows
                    new_row = row1.copy()
                    new_row.update({col: row2[col] for col in rel2.schema})
                    new_rows.append(new_row)
        
        return Relation(f"{rel1.name}_join_{rel2.name}", new_schema, new_rows)

    @staticmethod
    def set_or(rel1, rel2, _):
        # Union: Combine rows from both relations, remove duplicates
        if rel1.schema != rel2.schema:
            raise ValueError("Relations must have identical schemas for set_or")
        
        # Use set to remove duplicates (rows are dictionaries, so convert to tuple for hashability)
        row_tuples = {tuple(row.items()) for row in rel1.rows}
        row_tuples.update(tuple(row.items()) for row in rel2.rows)
        
        # Convert back to list of dictionaries
        new_rows = [dict(tup) for tup in row_tuples]
        return Relation(f"{rel1.name}_or_{rel2.name}", rel1.schema, new_rows)

    @staticmethod
    def set_and(rel1, rel2, _):
        # Intersection: Keep rows common to both relations
        if rel1.schema != rel2.schema:
            raise ValueError("Relations must have identical schemas for set_and")
        
        # Convert rows to tuples for comparison
        rel1_tuples = {tuple(row.items()) for row in rel1.rows}
        rel2_tuples = {tuple(row.items()) for row in rel2.rows}
        
        # Keep only common rows
        common_tuples = rel1_tuples.intersection(rel2_tuples)
        new_rows = [dict(tup) for tup in common_tuples]
        return Relation(f"{rel1.name}_and_{rel2.name}", rel1.schema, new_rows)

    @staticmethod
    def minus(rel1, rel2, _):
        # Difference: Keep rows in rel1 that are not in rel2
        if rel1.schema != rel2.schema:
            raise ValueError("Relations must have identical schemas for minus")
        
        # Convert rows to tuples for comparison
        rel1_tuples = {tuple(row.items()) for row in rel1.rows}
        rel2_tuples = {tuple(row.items()) for row in rel2.rows}
        
        # Keep rows in rel1 not in rel2
        diff_tuples = rel1_tuples - rel2_tuples
        new_rows = [dict(tup) for tup in diff_tuples]
        return Relation(f"{rel1.name}_minus_{rel2.name}", rel1.schema, new_rows)