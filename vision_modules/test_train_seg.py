import os
import torch
from transformers import SegformerFeatureExtractor, SegformerForSemanticSegmentation
from src.datasets.uavt import SemanticSegmentationDataset, id2label, label2id
from torchvision.transforms import transforms as T
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter
import evaluate
from torch import nn
from tqdm import tqdm

# Device setup
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Feature extractor and transforms
feature_extractor = SegformerFeatureExtractor(reduce_labels=False)
train_transforms = T.Compose([
    T.Resize((512, 512)),  # Resize images to 512x512
])
BASE_DIR = os.getcwd()
train_root_dir = os.path.join(BASE_DIR, "data/uavid/train")
val_root_dir = os.path.join(BASE_DIR, "data/uavid/val")

# Create datasets
train_dataset = SemanticSegmentationDataset(
    root_dir=train_root_dir,
    device=device,
    feature_extractor=feature_extractor,
    transforms=train_transforms
)
val_dataset = SemanticSegmentationDataset(
    root_dir=val_root_dir,
    device=device,
    feature_extractor=feature_extractor,
    transforms=train_transforms
)

# Create DataLoaders
train_dataloader = DataLoader(train_dataset, batch_size=6, shuffle=True)
val_dataloader = DataLoader(val_dataset, batch_size=6, shuffle=False)

# Load the model
model = SegformerForSemanticSegmentation.from_pretrained(
    'nvidia/mit-b0',
    id2label=id2label,
    label2id=label2id,
)
model.to(device)

# Setup evaluation metric
train_metric = evaluate.load("mean_iou")
# We'll reinitialize a separate metric instance for validation each epoch.
# Define optimizer
optimizer = torch.optim.AdamW(model.parameters(), lr=0.00006)

# Setup TensorBoard writer and checkpoint directory
writer = SummaryWriter(log_dir="runs/segformer_experiment")
checkpoint_dir = "checkpoints"
os.makedirs(checkpoint_dir, exist_ok=True)

# Check for an existing checkpoint to resume training
start_epoch = 0
checkpoint_files = [f for f in os.listdir(checkpoint_dir) if f.endswith(".pth")]
if checkpoint_files:
    # Assume checkpoint files are named as "segformer_epoch_{epoch}.pth"
    checkpoint_files.sort(key=lambda x: int(x.split("_")[-1].split(".")[0]))
    latest_checkpoint = checkpoint_files[-1]
    checkpoint_path = os.path.join(checkpoint_dir, latest_checkpoint)
    checkpoint = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])
    optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
    start_epoch = checkpoint["epoch"] + 1
    print(f"Resumed from checkpoint: {checkpoint_path} at epoch {start_epoch}")

num_epochs = 200
global_step = 0

# Training loop
model.train()
for epoch in range(start_epoch, num_epochs):
    print(f"Epoch: {epoch}")
    epoch_loss = 0.0

    # Training Phase
    for idx, batch in enumerate(tqdm(train_dataloader, desc=f"Training Epoch {epoch}")):
        pixel_values = batch["pixel_values"].to(device)
        labels = batch["labels"].to(device)

        optimizer.zero_grad()
        outputs = model(pixel_values=pixel_values, labels=labels)
        loss, logits = outputs.loss, outputs.logits

        loss.backward()
        optimizer.step()

        epoch_loss += loss.item()
        writer.add_scalar("Train/Batch_Loss", loss.item(), global_step)
        global_step += 1

        # Update training metric for logging (using current batch)
        with torch.no_grad():
            upsampled_logits = nn.functional.interpolate(
                logits,
                size=labels.shape[-2:],
                mode="bilinear",
                align_corners=False
            )
            predicted = upsampled_logits.argmax(dim=1)
            train_metric.add_batch(
                predictions=predicted.detach().cpu().numpy(),
                references=labels.detach().cpu().numpy()
            )

        if idx % 100 == 0 and idx != 0:
            computed_metrics = train_metric.compute(num_labels=len(id2label), ignore_index=255, reduce_labels=False)
            print(f"Epoch {epoch}, Step {idx}, Loss: {loss.item()}")
            print("Train Mean IoU:", computed_metrics["mean_iou"])
            print("Train Mean Accuracy:", computed_metrics["mean_accuracy"])
            writer.add_scalar("Train/Mean_IoU", computed_metrics["mean_iou"], global_step)
            writer.add_scalar("Train/Mean_Accuracy", computed_metrics["mean_accuracy"], global_step)

    avg_epoch_loss = epoch_loss / len(train_dataloader)
    writer.add_scalar("Train/Epoch_Loss", avg_epoch_loss, epoch)

    # Validation Phase
    model.eval()
    val_loss = 0.0
    val_metric = evaluate.load("mean_iou")  # Create a fresh metric instance for validation
    with torch.no_grad():
        for batch in tqdm(val_dataloader, desc="Validation"):
            pixel_values = batch["pixel_values"].to(device)
            labels = batch["labels"].to(device)
            outputs = model(pixel_values=pixel_values, labels=labels)
            loss, logits = outputs.loss, outputs.logits
            val_loss += loss.item()
            upsampled_logits = nn.functional.interpolate(
                logits,
                size=labels.shape[-2:],
                mode="bilinear",
                align_corners=False
            )
            predicted = upsampled_logits.argmax(dim=1)
            val_metric.add_batch(
                predictions=predicted.detach().cpu().numpy(),
                references=labels.detach().cpu().numpy()
            )
    avg_val_loss = val_loss / len(val_dataloader)
    val_metrics = val_metric.compute(num_labels=len(id2label), ignore_index=255, reduce_labels=False)
    print(f"Validation - Epoch: {epoch}, Loss: {avg_val_loss}, Mean IoU: {val_metrics['mean_iou']}, Mean Accuracy: {val_metrics['mean_accuracy']}")
    writer.add_scalar("Validation/Epoch_Loss", avg_val_loss, epoch)
    writer.add_scalar("Validation/Mean_IoU", val_metrics["mean_iou"], epoch)
    writer.add_scalar("Validation/Mean_Accuracy", val_metrics["mean_accuracy"], epoch)

    model.train()  # Return model to training mode

    # Save checkpoint at the end of the epoch
    checkpoint_path = os.path.join(checkpoint_dir, f"segformer_epoch_{epoch}.pth")
    torch.save({
        "epoch": epoch,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "loss": avg_epoch_loss,
    }, checkpoint_path)
    print(f"Checkpoint saved to {checkpoint_path}")

writer.close()
