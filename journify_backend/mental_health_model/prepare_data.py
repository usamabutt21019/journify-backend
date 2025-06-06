# prepare_data.py

import pandas as pd
from datasets import load_dataset

# Load the GoEmotions dataset
print("📦 Loading GoEmotions dataset...")
dataset = load_dataset("go_emotions", split="train")

# Get all 28 emotion label names from GoEmotions
label_names = dataset.features["labels"].feature.names
print(f"🧠 Using all {len(label_names)} emotion labels")

# Prepare dataset entries with multi-label binary vectors
records = []
for entry in dataset:
    if not entry["labels"]:  # Skip entries with no emotions
        continue

    # Create multi-hot vector for all 28 labels
    label_vector = [0] * len(label_names)
    for idx in entry["labels"]:
        label_vector[idx] = 1

    # Use first sentence as a pseudo title (for demo)
    text = entry["text"]
    sentences = text.split(". ")
    title = sentences[0].strip()[:60] if sentences else "Untitled"
    content = text.strip()

    record = {
        "title": title,
        "content": content,
    }
    # Add all emotion labels as separate columns with 0/1
    record.update({label_names[i]: label_vector[i] for i in range(len(label_names))})

    records.append(record)

# Convert to DataFrame
df = pd.DataFrame(records)

# Save processed dataset to CSV
output_path = "mental_health_model/mental_health_dataset.csv"
df.to_csv(output_path, index=False)

print(f"✅ Saved processed dataset with {len(df)} entries to {output_path}")
