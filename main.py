from relation import Relation
from operations import Operations
from executor import execute_query
from parser import parse_relations, parse_query

def main():
    #opens the file which contains the table, along with the query
    with open('sample_inputs.txt', 'r') as file:
        content = file.read().strip()
    
    #find the word "query" in the file, and store the query and also the table
    parts = content.split('Query:')
    relation_text = parts[0].strip()
    query_text = parts[1].strip() if len(parts) > 1 else ""

    #table is now a relation object which stores the table name, the column names, and the row values for each table
    relations = parse_relations(relation_text)
    
    if query_text:
        #parse the query and separate into the conditions, and which table its in (name and data)
        parsed_query = parse_query(query_text, relations)
        if parsed_query:
            result = execute_query(parsed_query)
            print("Result:\n", result) 
        else:
            print("Error: Invalid query")
    else:
        print("Error: No query provided")

if __name__ == '__main__':
    main()