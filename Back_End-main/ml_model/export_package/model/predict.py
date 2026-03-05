from ultralytics import YOLO
import argparse
import os

def predict_severity(model_path, image_path, distance=50.0):
    """
    Predict crack severity on an image using the trained YOLOv8 Classification ONNX model.
    Designed to return a clean dictionary suitable for fullstack API integration.
    """
    if not os.path.exists(model_path):
        return {"error": f"Model not found at {model_path}"}
        
    if not os.path.exists(image_path):
        return {"error": f"Image not found at {image_path}"}

    try:
        # Load the exported ONNX model
        # Using ONNX format is best for production / fullstack
        model = YOLO(model_path, task='classify')
        
        # Run inference
        results = model(image_path)
        
        # For classification models, results[0].probs contains class probabilities
        probs = results[0].probs
        class_names = results[0].names
        
        # Check if 'cracked' is one of the classes
        cracked_idx = -1
        for idx, name in class_names.items():
            if name.lower() == 'cracked':
                cracked_idx = idx
                break
                
        if cracked_idx == -1:
            return {"error": f"Could not find 'cracked' class in model output. Found classes: {class_names}"}
        
        predicted_class = class_names[probs.top1]
        confidence = float(probs.top1conf)
        
        # Step 1: Check if the image is actually a crack
        is_crack = (predicted_class.lower() == 'cracked')
        
        if not is_crack:
            return {
                "success": True,
                "image": os.path.basename(image_path),
                "is_crack": False,
                "predicted_class": predicted_class,
                "confidence": confidence,
                "message": "The uploaded image does not appear to contain a crack."
            }

        # Step 2: If it is a crack, calculate severity score using distance
        # Get the probability of the 'cracked' class (0.0 to 1.0)
        cracked_prob = float(probs.data[cracked_idx])
        base_severity = cracked_prob * 100
        
        # Adjust severity based on distance (default 50 cm)
        # Assuming that if the crack is further away, it's larger in reality to appear the same size
        adjusted_severity = base_severity * (distance / 50.0)
        final_severity_score = min(100, int(adjusted_severity))
        
        # Return a clean JSON-serializable dictionary
        return {
            "success": True,
            "image": os.path.basename(image_path),
            "is_crack": True,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "distance_cm": distance,
            "severity_score": final_severity_score,
            "message": f"Crack detected. Severity score adjusted for distance of {distance} cm."
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict Crack Severity API Wrapper")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_model_path = os.path.join(script_dir, "crack_severity.onnx")
    parser.add_argument("--model", type=str, default=default_model_path, help="Path to exported ONNX model")
    parser.add_argument("--image", type=str, required=True, help="Path to the uploaded image to test")
    parser.add_argument("--distance", type=float, default=50.0, help="Distance from camera to the crack in cm (default: 50)")
    
    args = parser.parse_args()
    
    result = predict_severity(args.model, args.image, args.distance)
    
    # In a real fullstack app, this would be returned as a JSON response
    # For command line testing, we just print the dictionary.
    import json
    print(json.dumps(result, indent=2))
