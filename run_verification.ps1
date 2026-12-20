# Module 6 Verification Script
# Run each success criterion and save output to files

Write-Host "Running Module 6 verification tests..." -ForegroundColor Cyan

# Test 1: Module 6 unit tests
Write-Host "`n1. Running test_module6.py..." -ForegroundColor Yellow
uv run pytest tests/test_module6.py -v | Out-File -FilePath "verify_1_module6.txt"
Write-Host "   Output saved to verify_1_module6.txt"

# Test 2: Full evals in replay mode
Write-Host "`n2. Running all evals in MODEL_MODE=replay..." -ForegroundColor Yellow
$env:MODEL_MODE = "replay"
uv run pytest evals | Out-File -FilePath "verify_2_evals.txt"
Write-Host "   Output saved to verify_2_evals.txt"

# Test 3: All tests
Write-Host "`n3. Running all tests..." -ForegroundColor Yellow
uv run pytest | Out-File -FilePath "verify_3_all.txt"
Write-Host "   Output saved to verify_3_all.txt"

Write-Host "`nVerification complete! Check the verify_*.txt files for results." -ForegroundColor Green
