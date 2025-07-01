
# ✅ Import libraries
import pandas as pd
import torch
from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModel, get_scheduler
from torch import nn
from tqdm import tqdm
import numpy as np 
# ✅ Upload your CSV file
# from google.colab import files
# uploaded = files.upload()


# ✅ Load your dataset
df = pd.read_csv("mental_health_dataset.csv")
df.head()
# ✅ Define dataset class (fixed version)
class MentalHealthDataset(Dataset):
    def __init__(self, df, tokenizer, max_len=256):
        self.df = df
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]

        # Safely convert title and content to strings to handle NaN or float
        title = str(row['title']) if pd.notna(row['title']) else ""
        content = str(row['content']) if pd.notna(row['content']) else ""
        full_text = title + " " + content

        inputs = self.tokenizer(
            full_text,
            padding='max_length',
            truncation=True,
            max_length=self.max_len,
            return_tensors="pt"
        )

        labels = torch.tensor(row[self.df.columns[4:]].values.astype(float), dtype=torch.float)

        return {
            'input_ids': inputs['input_ids'].squeeze(0),
            'attention_mask': inputs['attention_mask'].squeeze(0),
            'labels': labels
        }


# ✅ Split and prepare DataLoaders
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
train_df, val_df = train_test_split(df, test_size=0.1, random_state=42)
train_ds = MentalHealthDataset(train_df, tokenizer)
val_ds = MentalHealthDataset(val_df, tokenizer)
train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
val_loader = DataLoader(val_ds, batch_size=16)


# ✅ Define model
class MentalHealthClassifier(nn.Module):
    def __init__(self, num_labels):
        super().__init__()
        self.bert = AutoModel.from_pretrained("distilbert-base-uncased")
        self.classifier = nn.Sequential(
            nn.Linear(self.bert.config.hidden_size, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_labels),
            nn.Sigmoid()
        )

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        return self.classifier(outputs.last_hidden_state[:, 0])

# ✅ Train loop
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = MentalHealthClassifier(num_labels=len(df.columns[4:])).to(device)
optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)
loss_fn = nn.BCELoss()
num_epochs = 2

for epoch in range(num_epochs):
    model.train()
    total_loss = 0
    for batch in tqdm(train_loader):
        input_ids = batch['input_ids'].to(device)
        attention_mask = batch['attention_mask'].to(device)
        labels = batch['labels'].to(device).float()  # 👈 Fix: Convert to float

        optimizer.zero_grad()
        outputs = model(input_ids, attention_mask)
        loss = loss_fn(outputs, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()
    print(f"✅ Epoch {epoch + 1} Loss: {total_loss / len(train_loader):.4f}")



# ✅ Save model
label_names = df.columns[4:].tolist()
torch.save({
    'model_state_dict': model.state_dict(),
    'label_names': label_names
}, "mental_health_model.pt")

print("✅ Model saved as mental_health_model.pt")
