import os
import re

def scan_for_bypass(target_dir):
    """
    Acceptance Proof 2: No-Bypass Proof
    Scans Python files in the target directory for suspicious 
    manual state assignments that bypass evaluate_gate() or Journal.
    """
    print(f"Scanning {target_dir} for Gate bypasses...")
    
    # Simple regex to catch direct modification of state vars or manual file writes to 'wwl_state'
    suspicious_patterns = [
        re.compile(r"state\['phase'\]\s*="),
        re.compile(r"phase\s*=\s*['\"]CONTINUE['\"]"),
        re.compile(r"open\(['\"]wwl_state\.json['\"].*['\"]w['\"]"),
        re.compile(r"json\.dump\(.*wwl_state\.json")
    ]
    
    violations = 0
    for root, _, files in os.walk(target_dir):
        for file in files:
            if not file.endswith(".py"): continue
            
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                for idx, line in enumerate(lines):
                    for pattern in suspicious_patterns:
                        if pattern.search(line):
                            print(f"[VIOLATION] {filepath}:{idx+1}")
                            print(f"  -> {line.strip()}")
                            violations += 1
                            
    if violations == 0:
        print("[PASS] No manual state assignments or gate bypasses found.")
    else:
        print(f"[FAIL] Found {violations} potential bypasses. The Gate is not the sole authority.")

if __name__ == "__main__":
    scan_for_bypass(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "work-work-loop", "engine")))
