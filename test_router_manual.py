#!/usr/bin/env python3
"""Quick manual test of the tool router server."""

import json
from finnacle_tool_router_server.server import score_tool, TOOL_CATALOG

print("Testing tool router scoring...")
print()

# Test 1: Query for claims
query1 = "my expense claims"
print(f"Query: '{query1}'")
for tool_name, tool_info in TOOL_CATALOG.items():
    score = score_tool(tool_name, tool_info, query1)
    print(f"  {tool_name}: {score}")
print()

# Test 2: Query for handbook
query2 = "company policy"
print(f"Query: '{query2}'")
for tool_name, tool_info in TOOL_CATALOG.items():
    score = score_tool(tool_name, tool_info, query2)
    print(f"  {tool_name}: {score}")
print()

# Test 3: Exact match
query3 = "search_handbook"
print(f"Query: '{query3}'")
for tool_name, tool_info in TOOL_CATALOG.items():
    score = score_tool(tool_name, tool_info, query3)
    print(f"  {tool_name}: {score}")
print()

# Test 4: Meal limit (should match handbook)
query4 = "meal limit"
print(f"Query: '{query4}'")
for tool_name, tool_info in TOOL_CATALOG.items():
    score = score_tool(tool_name, tool_info, query4)
    print(f"  {tool_name}: {score}")
print()

print("Expected:")
print("  - 'my expense claims' scores get_my_expense_claims highest")
print("  - 'company policy' scores search_handbook highest")
print("  - 'search_handbook' gives 1.0 to search_handbook")
print("  - 'meal limit' scores search_handbook (has 'limit' keyword)")
