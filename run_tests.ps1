# Test runner script for Module 1

Write-Host "=== Running Module 1 Tests ===" -ForegroundColor Cyan
Write-Host ""

# Test 1: Unit tests
Write-Host "Test 1: Unit tests" -ForegroundColor Yellow
& .venv\Scripts\python.exe -m pytest tests/test_module1.py -v
Write-Host ""

# Test 2: CLI integration test
Write-Host "Test 2: CLI integration test" -ForegroundColor Yellow
& .venv\Scripts\python.exe ask.py "What is FinnacleDesk?" --as E012
Write-Host ""

# Test 3: Full system check
Write-Host "Test 3: Full system check" -ForegroundColor Yellow
& .venv\Scripts\python.exe check.py
Write-Host ""

Write-Host "=== Tests Complete ===" -ForegroundColor Cyan
