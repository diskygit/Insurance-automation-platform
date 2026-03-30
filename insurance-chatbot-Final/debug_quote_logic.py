import os
import sys

# Mocking the environment
current_dir = os.path.dirname(os.path.abspath(__file__))
artifacts_dir = os.path.join(current_dir, '..', 'insurance-automation', 'artifacts')

print(f"Artifacts Dir: {artifacts_dir}")
print(f"Exists: {os.path.exists(artifacts_dir)}")

# The ID we observed in the file listing
test_id = "TRACK-1770879118923" 

print(f"\nTesting ID: {test_id}")

try:
    subfolders = [d for d in os.listdir(artifacts_dir) if os.path.isdir(os.path.join(artifacts_dir, d))]
    print(f"Subfolders found: {len(subfolders)}")
    
    id_subfolder = next((folder for folder in subfolders if folder.startswith(test_id)), None)
    print(f"ID Subfolder match: {id_subfolder}")

    if not id_subfolder:
        print("RESULT: Pending (Subfolder not found)")
        sys.exit(0)

    subfolder_path = os.path.join(artifacts_dir, id_subfolder)
    print(f"Subfolder Path: {subfolder_path}")
    
    files = os.listdir(subfolder_path)
    print(f"Files in subfolder: {files}")
    
    quote_file = next((f for f in files if f.startswith(test_id) and '_quote.pdf' in f), None)
    print(f"Quote File match: {quote_file}")

    if quote_file:
        relative_path = os.path.join(id_subfolder, quote_file).replace('\\', '/')
        print(f"RESULT: Ready. Path: {relative_path}")
    else:
        print("RESULT: Pending (Quote file not found)")

except Exception as e:
    print(f"ERROR: {e}")
