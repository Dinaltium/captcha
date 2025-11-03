"""
Captcha Solver Module
Uses the trained ML model to predict captcha text from images
Model: CNN-RNN with CTC loss, 80x160 grayscale input, 6-character output
"""
import numpy as np
import json
import cv2
from tensorflow import keras
import tensorflow as tf
from PIL import Image
import io


class CaptchaSolver:
    def __init__(self, model_path=None, char_map_path=None, int_char_path=None):
        """Initialize the captcha solver with the trained model
        
        Model specifications:
        - Input: 75x160 grayscale images
        - Output: 6-character CAPTCHA
        - Character set: 53 unique characters (no 0, O, I, l, 1)
        - Architecture: CNN-RNN with CTC decoder
        """
        self.model = None
        self.char_to_int = None
        self.int_to_char = None
        
        # Model specifications (from training)
        self.img_height = 75
        self.img_width = 160
        self.captcha_length = 6
        
        # Get the models directory path
        import os
        script_dir = os.path.dirname(os.path.abspath(__file__))
        models_dir = os.path.join(os.path.dirname(script_dir), 'models')
        
        # Set default paths if not provided
        if model_path is None:
            model_path = os.path.join(models_dir, 'captcha_model_best.keras')
        if char_map_path is None:
            char_map_path = os.path.join(models_dir, 'char_to_int.json')
        if int_char_path is None:
            int_char_path = os.path.join(models_dir, 'int_to_char.json')
        
        # Try to load the model - use TF 2.15+ compatible loading
        model_paths_to_try = [
            model_path,
            os.path.join(models_dir, 'captcha_model.keras'),
            os.path.join(models_dir, 'captcha_model_best.h5'),
            os.path.join(models_dir, 'captcha_model.h5')
        ]
        
        import os
        # Set environment variable for Keras 3 compatibility
        os.environ['TF_USE_LEGACY_KERAS'] = '0'
        
        for path in model_paths_to_try:
            try:
                abs_path = os.path.abspath(path)
                print(f"🔍 Trying to load model from: {abs_path}")
                if os.path.exists(abs_path):
                    print(f"   File exists: {os.path.getsize(abs_path)} bytes")
                    
                    # For .keras files (Keras 3 format), load directly
                    if path.endswith('.keras'):
                        try:
                            # Use tf.keras.models.load_model with Keras 3 support
                            import tensorflow as tf
                            self.model = tf.keras.models.load_model(abs_path, compile=False)
                            print(f"✓ Loaded Keras 3 model from {path}")
                            break
                        except Exception as e:
                            print(f"   Keras 3 loading failed: {str(e)[:150]}")
                            continue
                    else:
                        # For .h5 files, use standard loading
                        self.model = keras.models.load_model(abs_path, compile=False)
                        print(f"✓ Loaded model from {path}")
                        break
                else:
                    print(f"   File not found at: {abs_path}")
            except Exception as e:
                print(f"   Error loading {path}: {str(e)[:200]}")
                continue
        
        if self.model is None:
            print(f"⚠️  Warning: Captcha model not available yet.")
            print(f"   Please place trained model in: {models_dir}")
            print(f"   Captcha solving will fail until model is available.")
        
        # Load character mappings
        try:
            with open(char_map_path, 'r') as f:
                self.char_to_int = json.load(f)
            print(f"✓ Loaded char_to_int mapping: {len(self.char_to_int)} characters")
        except Exception as e:
            print(f"⚠️  Warning: char_to_int.json not found")
        
        try:
            with open(int_char_path, 'r') as f:
                self.int_to_char = json.load(f)
            print(f"✓ Loaded int_to_char mapping")
        except Exception as e:
            # Create reverse mapping if int_to_char not found
            if self.char_to_int:
                self.int_to_char = {str(v): k for k, v in self.char_to_int.items()}
                print(f"✓ Created int_to_char mapping from char_to_int")
        
        print(f"✓ Captcha solver initialized (Model: {'Available' if self.model else 'Missing'})")
    
    def preprocess_image(self, image_bytes):
        """Preprocess the captcha image for model prediction
        
        Steps:
        1. Convert bytes to PIL Image
        2. Convert to grayscale
        3. Resize to 80x160 (height x width)
        4. Normalize to [0, 1]
        5. Add batch and channel dimensions
        
        Returns: numpy array of shape (1, 80, 160, 1)
        """
        # Convert bytes to image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB first (in case it's already grayscale or RGBA)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Convert RGB to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Resize to model input size: 80x160 (height, width)
        # Note: cv2.resize takes (width, height) as parameter
        img_resized = cv2.resize(gray, (self.img_width, self.img_height))
        
        # Normalize pixel values to [0, 1]
        img_normalized = img_resized.astype(np.float32) / 255.0
        
        # Add batch dimension and channel dimension: (1, 80, 160, 1)
        img_final = np.expand_dims(img_normalized, axis=0)  # Add batch
        img_final = np.expand_dims(img_final, axis=-1)      # Add channel
        
        return img_final
    
    def decode_prediction(self, prediction):
        """Decode the model prediction to text using CTC decoder
        
        The model outputs logits of shape (batch_size, sequence_length, num_classes)
        We use CTC greedy decoder to convert to text
        
        Args:
            prediction: Model output of shape (1, sequence_length, num_classes)
            
        Returns:
            str: Decoded CAPTCHA text (exactly 6 characters)
        """
        # Use CTC greedy decoder
        input_length = tf.fill((prediction.shape[0],), prediction.shape[1])
        
        # Decode using TensorFlow's CTC decoder
        decoded, _ = tf.keras.backend.ctc_decode(
            prediction,
            input_length=input_length,
            greedy=True
        )
        
        # Get the decoded sequence
        decoded_ints = decoded[0][0].numpy()
        
        print(f"🔍 Raw CTC output: {decoded_ints}")
        
        # Convert indices to characters
        captcha_text = ''
        for x in decoded_ints:
            idx = int(x)
            
            # Stop at blank token (-1) or when we have enough characters
            if idx == -1 or len(captcha_text) >= self.captcha_length:
                break
                
            key = str(idx)
            if key in self.int_to_char:
                char = self.int_to_char[key]
                captcha_text += char
                print(f"   {idx} ({key}) → '{char}'")
            else:
                print(f"   {idx} ({key}) → SKIP (not in mapping)")
        
        # Pad with spaces if too short (shouldn't happen with 100% accuracy)
        if len(captcha_text) < self.captcha_length:
            print(f"⚠️  Warning: Only got {len(captcha_text)} chars, padding...")
            captcha_text = captcha_text.ljust(self.captcha_length)
        
        # Trim if too long (shouldn't happen)
        captcha_text = captcha_text[:self.captcha_length]
        
        print(f"✓ Final captcha: '{captcha_text}' (length: {len(captcha_text)})")
        
        return captcha_text
    
    def solve(self, image_bytes):
        """
        Solve the captcha from image bytes
        
        Args:
            image_bytes: Raw bytes of the captcha image
            
        Returns:
            str: Predicted captcha text (or None if model not available)
        """
        # Check if model is available
        if self.model is None:
            print("⚠️  Captcha model not available. Manual captcha solving needed.")
            print("   Please retrain the model and place it in the project directory.")
            return None
        
        # Check if character mappings are available
        if self.int_to_char is None or self.char_to_int is None:
            print("⚠️  Character mappings not available.")
            return None
        
        try:
            print(f"🔍 Captcha image size: {len(image_bytes)} bytes")
            
            # Preprocess the image
            processed_image = self.preprocess_image(image_bytes)
            print(f"✓ Image preprocessed: shape {processed_image.shape}")
            
            # Make prediction
            prediction = self.model.predict(processed_image, verbose=0)
            print(f"✓ Model prediction done: shape {prediction.shape}")
            
            # Decode prediction
            captcha_text = self.decode_prediction(prediction)
            print(f"✓ Captcha predicted: {captcha_text} (length: {len(captcha_text)})")
            
            return captcha_text
            
        except Exception as e:
            import traceback
            print(f"✗ Error solving captcha: {str(e)}")
            print(f"✗ Traceback: {traceback.format_exc()}")
            return None