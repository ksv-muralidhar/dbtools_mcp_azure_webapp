from fastmcp import FastMCP
from db import get_db
from sqlalchemy import text


mcp = FastMCP("DB Tools")


@mcp.tool
def fetch_unique_values_in_columns(column_names: list[str], table_name: str):
    '''
    Returns **top 1000 sorted unique values** in a database table.
    Columns in column_names must be present in the table table_name.
    This tool must not be used for columns like id, company names, phone, fax.

    Args:
    column_names: list[str]: List of column names
    table_name: str: Name of the table containing column_names

    Returns:
    dict(column_name (str): unique_values (list[str]))
    '''
    restricted_column_names = ['id', 'Employees', 'company_name', 'Phone', 'Fax', 'Website', 'Company', 'Value']
    # db = next(get_db())
    result = dict()
    for column in column_names:
        if column:
            if column in restricted_column_names:
                result[column] = f'This tool returns lot of values for column {column} in table {table_name}, hence avoiding it. Please do not use this tool with this column'
            else:
                # query = text(f'SELECT DISTINCT({column}) AS {column} FROM {table_name} ORDER BY {column} LIMIT 1000')
                query = text(f'SELECT DISTINCT TOP 1000 [{column}] AS [{column}] FROM [{table_name}] ORDER BY [{column}]')
                try:
                    with get_db() as db:
                        query_result = db.execute(query).mappings().fetchall()
                except Exception as e:
                    result[column] = f"Failed to fetch unique values of {column} from table {table_name}. Reason: {e.args[0]}"
                else:
                    result[column] = [[*r.values()][0] for r in query_result]
    return result


@mcp.tool
def fetch_column_values_containing_search_string(column_name: str, table_name: str, search_string: str):
    '''
    Returns sorted **Top 100** values from a DB table column containing the search_string.
    The results returned are case-insensitive.
    For Example: If search_string is ab, then values returned will be [AB, ABC, BABC, ab, abc, abcd] but not [a, ba, acb]
    Columns in column_names must be present in the table table_name.

    Args:
    column_name: str: column name to search in
    table_name: str: Name of the table containing column_name
    search_string: str: String to search for

    Returns:
    search_results (list[str])
    '''
    # db = next(get_db())
    if column_name:
        # query = text(f"SELECT DISTINCT({column_name}) FROM {table_name} WHERE LOWER({column_name}) REGEXP '(^|[^a-z0-9_]){search_string.lower()}([^a-z0-9_]|$)' ORDER BY {column_name}")
        query = text(f"""
                    SELECT DISTINCT {column_name}
                    FROM {table_name}
                    WHERE PATINDEX(
                        '%[^a-z0-9_]{search_string.lower()}[^a-z0-9_]%',
                        LOWER({column_name})
                    ) > 0
                    OR LOWER({column_name}) LIKE '{search_string.lower()}%'
                    OR LOWER({column_name}) LIKE '%{search_string.lower()}'
                    OR LOWER({column_name}) = '{search_string.lower()}'
                    ORDER BY {column_name}
                    """)
        try:
            with get_db() as db:
                query_result = db.execute(query).mappings().fetchall()[:100]
        except Exception as e:
            return f"Failed to fetch values containing {search_string} from {column_name} from table {table_name}. Reason: {e.args[0]}"
        else:
            if query_result:
                return [[*r.values()][0] for r in query_result]
            else:
                return "No matches found"
    else:
        return "colum_name argument must not be empty or None"


@mcp.tool
def execute_sql_query_tool(query: str, limit: int=5):
    '''
        Returns the results of an SQL query by executing the query in the database.
        It should be used by the agent to exploare the database to gain additional information, if needed.
        ONLY SELECT Queries are allowed.
        LIMIT THE RESULTS TO PREVENT TOKEN EXPLOSION.
        The results returned will be a list of Python dictionaries representing each row with key as column name and value as row value.

        Args:
        query: str: Query to execute
        limit: int: Number of records to fetch.

        Returns:
        results (list[dict])
        '''
    # db = next(get_db())
    if query:
        try:
            with get_db() as db:
                query_result = db.execute(text(query)).mappings().fetchall()[:limit]
            query_result = [dict(result) for result in query_result]
        except Exception as e:
            return f"Failed to execute the query. Reason: {e.args[0]}"
        else:
            return query_result
    else:
        return "query must not be empty"


app = mcp.http_app(transport="streamable-http")
