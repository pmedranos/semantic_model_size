import sempy_labs as labs
import sempy.fabric as fabric

def format_size(bytes_val):
    """Convert bytes to KB, MB, or GB for readability."""
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024**2:
        return f"{bytes_val / 1024:.2f} KB"
    elif bytes_val < 1024**3:
        return f"{bytes_val / (1024**2):.2f} MB"
    else:
        return f"{bytes_val / (1024**3):.2f} GB"

workspaces_df = fabric.list_workspaces()
model_sizes = {}

for _, ws in workspaces_df.iterrows():
    ws_name = ws["Name"]
    ws_id = ws["Id"]
    print(f"\nProcessing workspace: {ws_name} ({ws_id})")

    try:
        # Use REST mode to avoid XMLA permission issues
        dfD = fabric.list_datasets(workspace=ws_id, mode="rest")
    except Exception as e:
        print(f"Skipping workspace {ws_name}: {e}")
        continue

    for _, r in dfD.iterrows():
        d_name = r.get("Name") or r.get("Dataset Name")
        d_id = r.get("Id") or r.get("Dataset Id")

        if d_id and d_name:
            try:
                if not labs.is_default_semantic_model(dataset=d_id, workspace=ws_id):
                    size_bytes = labs.get_semantic_model_size(dataset=d_id, workspace=ws_id)
                    size_readable = format_size(size_bytes)
                    model_sizes[f"{ws_name}/{d_name}"] = size_readable
                    print(f"Dataset: {d_name} | Size: {size_readable}")
            except Exception as e:
                print(f"Skipping dataset {d_name}: {e}")

print("\nSummary of model sizes:")
for k, v in model_sizes.items():
    print(f"{k}: {v}")
