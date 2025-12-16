from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import base64
from io import BytesIO
import json
import math

app = Flask(__name__)
app.secret_key = 'your_secret_key'
UPLOAD_FOLDER = 'uploads'
MODEL_FOLDER = 'models'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)

model_path = os.path.join(MODEL_FOLDER, 'model.pkl')
scaler_path = os.path.join(MODEL_FOLDER, 'scaler.pkl')
metrics_path = os.path.join(MODEL_FOLDER, 'metrics.pkl')

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'dataset' in request.files:
            file = request.files['dataset']
            if file.filename.endswith('.csv'):
                filepath = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(filepath)
                df = pd.read_csv(filepath)
                X = df.iloc[:, :-1]
                y = df.iloc[:, -1]
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
                model = RandomForestRegressor()
                model.fit(X_train, y_train)
                
                # Calculate metrics on test set
                y_pred = model.predict(X_test)
                r2 = r2_score(y_test, y_pred)
                rmse = math.sqrt(mean_squared_error(y_test, y_pred))
                mae = mean_absolute_error(y_test, y_pred)
                
                # Also calculate training accuracy
                y_train_pred = model.predict(X_train)
                train_r2 = r2_score(y_train, y_train_pred)
                
                metrics = {
                    'r2_score': r2,
                    'train_r2': train_r2,
                    'rmse': rmse,
                    'mae': mae,
                    'accuracy': r2 * 100  # R² as percentage accuracy
                }
                
                pickle.dump(model, open(model_path, 'wb'))
                pickle.dump(scaler, open(scaler_path, 'wb'))
                pickle.dump(metrics, open(metrics_path, 'wb'))
                
                flash(f'Model trained successfully! Accuracy: {metrics["accuracy"]:.2f}%', 'success')
                return redirect(url_for('index'))
            else:
                flash('Please upload a CSV file.', 'danger')
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        model = pickle.load(open(model_path, 'rb'))
        scaler = pickle.load(open(scaler_path, 'rb'))
        input_data = [float(request.form[f'param{i+1}']) for i in range(int(request.form['num_params']))]
        input_scaled = scaler.transform([input_data])
        prediction = model.predict(input_scaled)[0]

        # Load metrics if available
        metrics = {'accuracy': 0}
        try:
            metrics = pickle.load(open(metrics_path, 'rb'))
        except:
            pass

        return jsonify({
            'prediction': prediction,
            'accuracy': metrics.get('accuracy', 0)
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/get_columns', methods=['POST'])
def get_columns():
    files = os.listdir(UPLOAD_FOLDER)
    if not files:
        return jsonify({'columns': []})
    df = pd.read_csv(os.path.join(UPLOAD_FOLDER, files[-1]))
    columns = df.columns[:-1].tolist()
    return jsonify({'columns': columns})

@app.route('/plot', methods=['GET'])
def plot():
    files = os.listdir(UPLOAD_FOLDER)
    if not files:
        return jsonify({'plot': None, 'error': 'No data available'})
    
    try:
        df = pd.read_csv(os.path.join(UPLOAD_FOLDER, files[-1]))
        
        # Create a figure with matplotlib and seaborn
        fig, axes = plt.subplots(2, 1, figsize=(12, 10))
        sns.set_style("whitegrid")
        
        # Plot 1: Feature columns
        ax1 = axes[0]
        feature_cols = df.columns[:-1]
        for col in feature_cols:
            ax1.plot(df.index, df[col], marker='o', label=col, linewidth=2)
        
        ax1.set_title('Input Features Data Trends', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Data Point', fontsize=11)
        ax1.set_ylabel('Value', fontsize=11)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Target column
        ax2 = axes[1]
        target_col = df.columns[-1]
        ax2.plot(df.index, df[target_col], marker='s', label=target_col, linewidth=2, color='red')
        ax2.fill_between(df.index, df[target_col], alpha=0.3, color='red')
        
        ax2.set_title('Output Target Data Trends', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Data Point', fontsize=11)
        ax2.set_ylabel('Value', fontsize=11)
        ax2.legend(loc='best')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Convert plot to base64 image
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        img_str = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return jsonify({'plot': f'data:image/png;base64,{img_str}', 'error': None})
    except Exception as e:
        return jsonify({'plot': None, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)
