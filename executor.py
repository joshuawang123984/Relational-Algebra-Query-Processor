from operations import Operations

queries_map = {
    'select': Operations.select,
    'project': Operations.project,
    'join': Operations.join,
    'set_or': Operations.set_or,
    'set_and': Operations.set_and,
    'minus': Operations.minus
}
def execute_query(parsed_query):    
    query_type = parsed_query['type']
    source = parsed_query['source']
    cond = parsed_query['cond']
    
    if query_type in ['select', 'project']:
        # Single-relation operations: pass source and cond directly
        return queries_map[query_type](source, cond)
    elif query_type in ['join', 'set_or', 'set_and', 'minus']:
        # Two-relation operations: unpack source tuple
        if not isinstance(source, tuple) or len(source) != 2:
            raise ValueError(f"Query type '{query_type}' requires a tuple of two relations")
        return queries_map[query_type](source[0], source[1], cond)
    else:
        raise ValueError(f"Unsupported query type: {query_type}")