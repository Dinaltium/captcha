This is the info of my model that was trained

VTU University CAPTCHA Recognition Model
📊 Model Overview
A high-accuracy deep learning model for recognizing 6-character alphanumeric CAPTCHAs from VTU University using CNN-RNN architecture with CTC loss.
Performance Metrics

Overall Accuracy: 99.90%
Character-Level Accuracy: 100% across all 6 positions
Training Dataset: 38,829 labeled CAPTCHA images
Test Results: 999/1000 correct predictions


🎯 Model Specifications
Input Specifications

Image Dimensions: 80 x 160 pixels (height x width)
Color Format: Grayscale (1 channel)

Original images are RGB (3 channels), converted during preprocessing


CAPTCHA Length: Fixed 6 characters
Character Set: 53 unique characters

  23456789ABCDEFGHJKLMNPRSTUVWXYZabcdefghjkmnprstuvwxyz
Note: Excludes confusing characters: 0, O, I, l, 1
Model Architecture
Input Layer (80, 160, 1)
    ↓
Rescaling (Normalization)
    ↓
3x Convolutional Blocks
├─ Conv2D (filters: 32 → 64 → 128)
├─ BatchNormalization
├─ MaxPooling2D (2x2)
└─ Dropout (0.2)
    ↓
Additional Processing Block
├─ Conv2D (256 filters)
├─ BatchNormalization
└─ MaxPooling2D (2x2)
    ↓
Permute Layer (transpose dimensions)
    ↓
Reshape (sequence_length=20, features=2560)
    ↓
2x Bidirectional LSTM Layers (128 units each)
└─ Dropout (0.3)
    ↓
Dense Output Layer (54 units - 53 chars + blank)
    ↓
CTC Decode
Key Architecture Details

Sequence Length: 20 (after 3 pooling layers: 160/8 = 20)
Feature Dimension: 2560 (after pooling: (80/8) × 256 = 10 × 256)
Output Classes: 54 (53 characters + 1 CTC blank token)
Loss Function: CTC (Connectionist Temporal Classification)
Optimizer: Adam


🏋️ Training Details
Dataset Information

Total Images: 38,829 CAPTCHA images
Train/Validation Split: 80/20

Training: ~31,063 images
Validation: ~7,766 images


Data Source: VTU University CAPTCHA dataset
Labeling: Filenames contain the correct CAPTCHA text (e.g., S9nB84.png)

Training Configuration
python# Hyperparameters
batch_size = 16
epochs = 50 (with early stopping)
learning_rate = Adam default (0.001)

# Image preprocessing
image_height = 80
image_width = 160
channels = 1 (grayscale)

# Data augmentation: None (CAPTCHAs should not be augmented)
Training Process

Data Loading: Images read from folder, labels extracted from filenames
Preprocessing:

RGB → Grayscale conversion
Resize to 80x160
Normalization (0-255 → 0-1)


Character Encoding:

Characters mapped to integers (0-52)
Saved in char_to_int.json and int_to_char.json


Training:

CTC loss with label length = 6, input length = 20
ModelCheckpoint saves best model
EarlyStopping with patience=5


Output:

captcha_model.keras (final model)
captcha_model_best.keras (best checkpoint)
char_to_int.json (character mappings)
int_to_char.json (reverse mappings)



Training Time

Hardware: GPU (Google Colab T4/P100)
Duration: ~2-3 hours for 50 epochs
Convergence: Typically converges within 20-30 epochs


📁 Model Files
Required Files
captcha_model.keras          # Trained model (recommended format)
char_to_int.json            # Character to integer mapping
int_to_char.json            # Integer to character mapping (optional)
File Formats

Model Format: .keras (Keras 3.x native format)

Better compatibility than .h5
No serialization issues with custom layers


Mapping Format: JSON dictionary

json  // char_to_int.json
  {
    "2": 0, "3": 1, "4": 2, ..., "z": 52
  }