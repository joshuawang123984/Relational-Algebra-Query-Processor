import re
from relation import Relation

#parses tables into their name, column names, and the row values, then creates an instance of the relation calass and returns it
def parse_relations(text):
    relations = {}
    relation_texts = re.finditer(r'(\w+)\s*\(([^)]+)\)\s*=\s*\{([^}]*)\}', text.strip(), re.DOTALL)
    
    for match in relation_texts:
        name = match.group(1)
        columns = [col.strip() for col in match.group(2).strip().split(',')]
        rows_text = match.group(3).strip()
        
        rows = []
        for line in rows_text.split('\n'):
            if line.strip():
                values = [v.strip().strip('"') for v in line.split(',')]
                if len(values) != len(columns):
                    raise ValueError(f"Mismatched columns and values in relation {name}: {line}")
                row = dict(zip(columns, values))
                rows.append(row)
        print("name:", name)
        print("columns:", columns)
        print("rows_text:", rows_text)
        relations[name] = Relation(name, columns, rows)
    
    if not relations:
        raise ValueError("No valid relations found in input text")
    
    return relations

#parses query by looking for keyword along with the conditions, and which table its in (name and data)
def parse_query(query_str, relations):
    if query_str.startswith('select'):
        match = re.match(r'select\s+(.+?)\s*\((.+?)\)', query_str.strip())
        if match:
            cond_str = match.group(1).strip()
            source_name = match.group(2).strip()
            source = relations.get(source_name)

            if source:
                return {'type': 'select', 'cond': cond_str, 'source': source}

    # project: project <cols> (<rel>)
    elif query_str.startswith('project'):
        match = re.match(r'project\s+(.+?)\s*\((.+?)\)', query_str)
        if match:
            cols_str = match.group(1).strip()
            source_name = match.group(2).strip()
            source = relations.get(source_name)
            if not source:
                raise ValueError(f"Relation {source_name} not found")
            # Validate columns
            cols = [col.strip() for col in cols_str.split(',')]
            invalid_cols = [col for col in cols if col not in source.schema]
            if invalid_cols:
                raise ValueError(f"Invalid columns in project: {invalid_cols}")
            return {'type': 'project', 'cond': cols_str, 'source': source}
    
    # join: join <rel1>.<col1> = <rel2>.<col2> (<rel1>, <rel2>)
    elif query_str.startswith('join'):
        match = re.match(r'join\s+(.+?)\s*\((.+?),\s*(.+?)\)', query_str)
        if match:
            cond_str = match.group(1).strip()
            rel1_name = match.group(2).strip()
            rel2_name = match.group(3).strip()
            rel1 = relations.get(rel1_name)
            rel2 = relations.get(rel2_name)
            if not rel1 or not rel2:
                raise ValueError(f"Relation not found: {rel1_name or rel2_name}")
            # Validate join condition (e.g., "R.EID = S.EID")
            if not re.match(r'\w+\.\w+\s*=\s*\w+\.\w+', cond_str):
                raise ValueError(f"Invalid join condition: {cond_str}")
            return {'type': 'join', 'cond': cond_str, 'source': (rel1, rel2)}
    
    # set_or: set_or (<rel1>, <rel2>)
    elif query_str.startswith('set_or'):
        match = re.match(r'set_or\s*\((.+?),\s*(.+?)\)', query_str)
        if match:
            rel1_name = match.group(1).strip()
            rel2_name = match.group(2).strip()
            rel1 = relations.get(rel1_name)
            rel2 = relations.get(rel2_name)
            if not rel1 or not rel2:
                raise ValueError(f"Relation not found: {rel1_name or rel2_name}")
            return {'type': 'set_or', 'cond': None, 'source': (rel1, rel2)}
    
    # set_and: set_and (<rel1>, <rel2>)
    elif query_str.startswith('set_and'):
        match = re.match(r'set_and\s*\((.+?),\s*(.+?)\)', query_str)
        if match:
            rel1_name = match.group(1).strip()
            rel2_name = match.group(2).strip()
            rel1 = relations.get(rel1_name)
            rel2 = relations.get(rel2_name)
            if not rel1 or not rel2:
                raise ValueError(f"Relation not found: {rel1_name or rel2_name}")
            return {'type': 'set_and', 'cond': None, 'source': (rel1, rel2)}
    
    # minus: minus (<rel1>, <rel2>)
    elif query_str.startswith('minus'):
        match = re.match(r'minus\s*\((.+?),\s*(.+?)\)', query_str)
        if match:
            rel1_name = match.group(1).strip()
            rel2_name = match.group(2).strip()
            rel1 = relations.get(rel1_name)
            rel2 = relations.get(rel2_name)
            if not rel1 or not rel2:
                raise ValueError(f"Relation not found: {rel1_name or rel2_name}")
            return {'type': 'minus', 'cond': None, 'source': (rel1, rel2)}
    
    raise ValueError(f"Invalid query: {query_str}")