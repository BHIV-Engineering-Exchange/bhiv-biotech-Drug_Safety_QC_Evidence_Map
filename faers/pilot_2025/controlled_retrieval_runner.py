from pathlib import Path
from faers.pilot_2025.retrieval import load_config, retrieve_medicine

test_root = Path("faers/pilot_2025/controlled_test_20261231")

if test_root.exists():
    raise FileExistsError(f"Test folder already exists: {test_root}")

config = load_config()
config["retrieval"]["page_size"] = 5

result = retrieve_medicine(
    config=config,
    medicine="ATORVASTATIN",
    output_directory=test_root / "raw",
    max_pages=1
)

print("\nCONTROLLED TEST RESULT")
print("Records saved:", result["records_saved"])
print("Pages saved:", result["pages_saved"])
print("Retrieval complete:", result["retrieval_complete"])
print("Quality review required:", result["data_quality_review_required"])
print("Quality audit:", result["quality_audit_file"])
