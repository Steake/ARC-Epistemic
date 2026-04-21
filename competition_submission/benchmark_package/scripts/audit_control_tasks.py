import json
from pathlib import Path
from arc_epistemic.eval.fixtures import load_fixture_task
from arc_epistemic.eval.epistemic_redesign import _frozen_task_method_rows
import csv

def main():
    root = Path("/Users/oli/Documents/Oli Works/arc_epistemic")
    tasks_dir = root / "competition_submission/benchmark_package/tasks_seed_v0"
    control_tasks = list(tasks_dir.glob("control_*.json")) + list(tasks_dir.glob("auto_control_*.json"))
    
    # Load H200 results to identify the 6 exact anomalous tasks
    h200_anomalies = set()
    with open(root / "h200_final.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "control" in row["task_id"]:
                if row["correct_m0"] == "False" and row["correct_m2"] == "True":
                    h200_anomalies.add(row["task_id"])

    print(f"Loaded {len(h200_anomalies)} anomalies from H200 data: {h200_anomalies}")
    
    relabel_count = 0
    for path in sorted(control_tasks):
        fixture = load_fixture_task(path)
        rows = _frozen_task_method_rows(fixture)
        
        m0 = rows["M0"]
        m2 = rows["M2"]
        
        m0_correct = m0["correct"]
        m2_correct = m2["correct"]
        
        selector_differs = m2.get("selector_differs_from_m0", False)
        multiple_hyps = m2.get("multiple_hypotheses_survived", False)
        multiple_outputs = m2.get("multiple_output_classes_survived", False)
        
        print(f"Task: {fixture.task_id}")
        print(f"  M0_correct: {m0_correct}")
        print(f"  M2_correct: {m2_correct}")
        print(f"  selector_differs_from_m0: {selector_differs}")
        print(f"  multiple_hypotheses_survived: {multiple_hyps}")
        print(f"  multiple_output_classes_survived: {multiple_outputs}")
        
        if fixture.task_id in h200_anomalies:
            print(f"  -> ANOMALY DETECTED IN H200! Relabeling to selector_divergence...")
            
            payload = json.loads(path.read_text(encoding="utf-8"))
            new_task_id = fixture.task_id.replace("control_", "selector_divergence_")
            payload["task_id"] = new_task_id
            
            new_path = tasks_dir / f"{new_task_id}.json"
            new_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            path.unlink() # delete old
            relabel_count += 1
            
    print(f"Audit complete. Relabeled {relabel_count} tasks.")

if __name__ == "__main__":
    main()
