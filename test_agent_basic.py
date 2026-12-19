#!/usr/bin/env python3
"""Quick test to verify agent structure is correct."""

import asyncio
from agent import AgentState, model_step, tool_step, should_continue, END
from google.genai import types

print("Testing agent structure...")
print()

# Test 1: AgentState has all required fields
print("Test 1: AgentState fields")
required_fields = [
    "conversation", "steps", "ai_calls", "input_tokens", 
    "output_tokens", "total_tokens", "tool_results", "tools", "asker_id", "session"
]
state_annotations = AgentState.__annotations__
for field in required_fields:
    has_field = field in state_annotations
    print(f"  {field}: {'PASS' if has_field else 'FAIL'}")
print()

# Test 2: should_continue returns correct types
print("Test 2: should_continue logic")

# Mock state at limit
state_at_limit = {
    "conversation": [types.Content(role="user", parts=[types.Part(text="test")])],
    "ai_calls": 4,
    "steps": [], "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
    "tool_results": [], "tools": [], "asker_id": "E012", "session": None
}
result1 = should_continue(state_at_limit)
print(f"  At MAX_AI_CALLS (4): {result1} (expected END) - {'PASS' if result1 == END else 'FAIL'}")

# Mock state with tool calls
mock_call = types.FunctionCall(name="test_tool", args={}, id="1")
state_with_tools = {
    "conversation": [types.Content(role="model", parts=[types.Part(function_call=mock_call)])],
    "ai_calls": 2,
    "steps": [], "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
    "tool_results": [], "tools": [], "asker_id": "E012", "session": None
}
result2 = should_continue(state_with_tools)
print(f"  With tool_calls: {result2} (expected 'tools') - {'PASS' if result2 == 'tools' else 'FAIL'}")

# Mock state with just text (no tool calls)
state_with_text = {
    "conversation": [types.Content(role="model", parts=[types.Part(text="Done")])],
    "ai_calls": 2,
    "steps": [], "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
    "tool_results": [], "tools": [], "asker_id": "E012", "session": None
}
result3 = should_continue(state_with_text)
print(f"  With text only: {result3} (expected END) - {'PASS' if result3 == END else 'FAIL'}")

print()
print("Agent structure tests complete!")
