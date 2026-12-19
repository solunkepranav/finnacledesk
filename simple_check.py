"""Simple check to verify our functions work."""
import check

# Run each check function individually
print("Running simple checks...")
print()

try:
    result = check.check_env_settings()
    print(f"Env settings: {'PASS' if result else 'FAIL'}")
except Exception as e:
    print(f"Env settings: ERROR - {e}")

try:
    result = check.check_handbook_index()
    print(f"Handbook index: {'PASS' if result else 'FAIL'}")
except Exception as e:
    print(f"Handbook index: ERROR - {e}")

print()
print("Quick checks done!")
