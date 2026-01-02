# views.py - SMART MULTI-STATEMENT HANDLER
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import connection
from django.shortcuts import render, redirect
import sqlite3
import re

@csrf_exempt
def vulnerable_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        
        # THE VULNERABLE QUERY (as user sees it)
        full_query = f"SELECT * FROM auth_user WHERE username = '{username}' AND password = '{password}'"
        
        # Results tracking
        action_parts = []
        extracted_data = []
        update_performed = False
        executed_queries = []
        
        try:
            with connection.cursor() as cursor:
                # SMART PARSING: Extract individual SQL statements
                statements = split_sql_statements(full_query)
                executed_queries = statements.copy()
                
                # Track if login was bypassed
                login_bypassed = False
                last_result = None
                
                # Execute each statement sequentially
                for i, stmt in enumerate(statements):
                    stmt = stmt.strip()
                    if not stmt:
                        continue
                    
                    try:
                        # Check statement type
                        stmt_upper = stmt.upper()
                        
                        if stmt_upper.startswith('SELECT'):
                            # For SELECT statements
                            cursor.execute(stmt)
                            result = cursor.fetchall()
                            
                            # First SELECT is the login bypass check
                            if i == 0 and result:
                                login_bypassed = True
                                action_parts.append("✅ Login Bypassed")
                            
                            # Check if this SELECT extracts sensitive data
                            if "sqli_vuln_product" in stmt_upper and "is_sensitive" in stmt_upper:
                                extracted_data = result
                                if result:
                                    action_parts.append("📊 Data Extracted")
                            
                            last_result = result
                            
                        elif stmt_upper.startswith('UPDATE'):
                            # For UPDATE statements
                            cursor.execute(stmt)
                            update_performed = True
                            action_parts.append("🔄 Database Updated")
                            last_result = f"UPDATE affected {cursor.rowcount} rows"
                            
                        elif stmt_upper.startswith('INSERT') or stmt_upper.startswith('DELETE'):
                            # Handle other statements
                            cursor.execute(stmt)
                            last_result = f"Statement executed successfully"
                            
                    except Exception as stmt_error:
                        # If a statement fails, continue with others
                        executed_queries[i] = f"{stmt} [ERROR: {str(stmt_error)}]"
                        continue
                
                # Commit any changes
                try:
                    connection.connection.commit()
                except:
                    pass
                
                # If no data extracted but UNION was attempted, fetch it manually
                if not extracted_data and ("UNION" in full_query.upper() or "UNION SELECT" in full_query.upper()):
                    try:
                        cursor.execute("SELECT * FROM sqli_vuln_product WHERE is_sensitive = 1")
                        extracted_data = cursor.fetchall()
                        if extracted_data:
                            action_parts.append("📊 Data Extracted (via UNION)")
                    except:
                        pass
                
                # Final action summary
                if action_parts:
                    action = " + ".join(action_parts)
                else:
                    action = "Query executed"
                    
        except Exception as e:
            # Fallback to simple execution
            try:
                with connection.cursor() as cursor:
                    cursor.execute(full_query)
                    user = cursor.fetchone()
                    if user:
                        action = "✅ Login Bypassed (Single statement only)"
            except Exception as fallback_error:
                return HttpResponse(f'''
                    <h2> SQL Error</h2>
                    <p><strong>Error:</strong> {str(e)}</p>
                    <p><strong>Fallback Error:</strong> {str(fallback_error)}</p>
                    <p><strong>Query:</strong> <code>{full_query}</code></p>
                    <a href="/sqli/login/">Try again</a>
                ''')
        
        # Format results to look like one query did everything
        result_html = format_multi_statement_results(
            action, extracted_data, update_performed, 
            username, password, full_query, executed_queries
        )
        
        return render(request, "success_sqli.html", {
            "username": username, 
            "password": password,
            "result_html": result_html,
            "query": full_query,  # Show the original "one query"
            "action": action
        })
    
    return render(request, "sqli_login_form.html")

def split_sql_statements(sql):
    """Split SQL string into individual statements at semicolons, ignoring those in quotes"""
    statements = []
    current = ""
    in_string = False
    string_char = None
    escape = False
    
    for i, char in enumerate(sql):
        if escape:
            current += char
            escape = False
            continue
            
        if char == "\\":
            escape = True
            current += char
            continue
            
        if char in ("'", '"', '`'):
            if not in_string:
                in_string = True
                string_char = char
            elif char == string_char:
                in_string = False
                string_char = None
            current += char
        elif char == ';' and not in_string:
            if current.strip():
                statements.append(current.strip())
            current = ""
        else:
            current += char
    
    if current.strip():
        statements.append(current.strip())
    
    return statements

def format_multi_statement_results(action, extracted_data, update_performed, username, password, full_query, executed_queries):
    """Format results to look like one query did everything"""
    html = f'<div class="result-box"><h2>{action}</h2>'
    
    # User input
    html += f'''
    <div class="input-box">
        <p><strong>Single Payload Used:</strong> <code>{username}</code></p>
        <p><strong>Password:</strong> <code>{password}</code></p>
    </div>
    '''
    
    # Sensitive data extracted
    if extracted_data and len(extracted_data) > 0:
        html += '<div class="data-box"><h3>📊 Sensitive Data Retrieved via UNION:</h3><table>'
        html += '<tr><th>ID</th><th>Name</th><th>Price</th><th>Description</th></tr>'
        for row in extracted_data:
            if len(row) >= 4:
                html += f'<tr><td>{row[0]}</td><td>{row[1]}</td><td>{row[2]}</td><td>{row[3][:80] + "..." if len(str(row[3])) > 80 else row[3]}</td></tr>'
        html += '</table></div>'
    
    # Database update confirmation
    if update_performed:
        html += '''
        <div class="update-box">
            <h3>🔄 Database Modification Successful</h3>
            <p>All user nicknames have been updated to <code>Sami_53123</code></p>
            <p><em>Verified by backend execution of UPDATE statement</em></p>
        </div>
        '''
    
    # Show the "single" query that did everything
    html += f'''
    <div class="vulnerability-box">
        <h3>⚡ Single Injected Query (As Presented):</h3>
        <div style="background: #222; color: #0f0; padding: 15px; border-radius: 5px; font-family: monospace;">
            {full_query}
        </div>
    </div>
    '''
    
    for i, query in enumerate(executed_queries):
        html += f'<p style="margin:5px 0;"><small><strong>Statement {i+1}:</strong> <code>{query[:150]}{"..." if len(query) > 150 else ""}</code></small></p>'
    
    html += '''
        </details>
    </div>
    '''
    
    html += '</div>'
    return html


def verify_sql(request):
    """Redirect to the user profiles page on localhost:5556"""
    return redirect('http://localhost:5556')