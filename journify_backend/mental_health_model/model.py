import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel

# Define model architecture
class MentalHealthClassifier(nn.Module):
    def __init__(self, num_labels):
        super(MentalHealthClassifier, self).__init__()
        self.bert = AutoModel.from_pretrained("distilbert-base-uncased")
        self.dropout = nn.Dropout(0.3)
        self.classifier = nn.Sequential(
            nn.Linear(self.bert.config.hidden_size, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_labels)
        )
        self.sigmoid = nn.Sigmoid()

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.last_hidden_state[:, 0]
        out = self.dropout(pooled)
        return self.sigmoid(self.classifier(out))




# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

def load_model(model_path):
    checkpoint = torch.load(model_path, map_location=torch.device('cpu'))
    label_names = checkpoint['label_names']
    model = MentalHealthClassifier(num_labels=len(label_names))
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    return model, label_names


# Predict function
def predict(text, model, tokenizer, label_names):
    model.eval()
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=256)
    with torch.no_grad():
        outputs = model(inputs["input_ids"], inputs["attention_mask"])
    scores = outputs.squeeze(0).tolist()

    # Ensure we return a dictionary of label: score
    return {
        label: float(score)
        for label, score in zip(label_names, scores)
    }
