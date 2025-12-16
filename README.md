# ML Model Trainer & Predictor (Flask)

## Features
- Upload a CSV dataset for training a machine learning model
- Model is trained and saved as a pickle file
- Enter input parameters to predict output using the trained model
- Plotly-based data visualization on the frontend

## Project Structure
- `app.py`: Main Flask application
- `templates/index.html`: Frontend HTML (single page)
- `static/style.css`: CSS for styling
- `uploads/`: Uploaded datasets
- `models/`: Saved model and scaler pickle files
- `requirements.txt`: Python dependencies

## How to Run
1. **Install dependencies** (in the project folder):
   ```powershell
   pip install -r requirements.txt
   ```
2. **Start the Flask app**:
   ```powershell
   python app.py
   ```
3. **Open your browser** and go to [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Usage
- Upload a CSV file (last column is the target/output, others are input features)
- After training, enter input values to get predictions
- View data visualization below the prediction form

---

**Note:** This is a basic demo. For production, add error handling, security, and model selection features.
