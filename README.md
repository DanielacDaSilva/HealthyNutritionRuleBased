# Healthy Nutrition Misinformation Detector (Rule-Based Version)

This project is a rule-based system created to identify misleading, unsafe, or scientifically inaccurate nutrition and weight-loss claims. The detector evaluates text using structured patterns, keyword groups, synonym sets, numeric logic, and validated medical thresholds. It does not use machine learning in this version and produces consistent, explainable results.

## Overview

The system analyzes any text related to diets, weight loss, or general nutrition. It detects unrealistic expectations, unsafe recommendations, and incorrect health information. Based on the rules triggered, the system assigns one of three risk levels: Safe, Warning, or Misinformation.

## How the Detector Works

The main logic is implemented in detector.py.  
The detector identifies patterns such as:

- Very rapid weight loss claims  
- Detox or "juice only" instructions  
- Extreme calorie deficits  
- Elimination of entire food groups  
- Statements like zero carbs, zero sugar, zero fat  
- Metabolism myths  
- Unsafe numeric combinations exceeding medical limits

The detector extracts numbers from text and verifies whether claims exceed safe standards. Medical guidelines consider more than 1 to 2 pounds of fat loss per week unsafe. Any rate above this threshold is flagged.

Absolute language is also identified. Examples such as permanent carb removal or complete sugar elimination violate nutritional safety principles.

## Scoring System

The scoring logic is implemented in scoring_engine.py.  
It converts rule detections into a numeric score from 0 to 100 and assigns:

0 to 24: Safe  
25 to 59: Warning  
60 to 100: Misinformation

Results also include explanations and highlighted phrases that indicate why the text was flagged.

## Project Structure

healthy_nutrition_misinformation_detector  
|-- app.py  
|-- detector.py  
|-- scoring_engine.py  
|-- health_data.json  
|-- doctors_db.json  
|-- articles.json  
|-- requirements.txt  
|-- static/  
|   |-- style.css  
|-- templates/  
|   |-- index.html  
|   |-- full_report.html  
|   |-- experts.html  
|   |-- dashboard.html  
|   |-- login.html  
|   |-- register.html  
|   |-- calculator.html  
|   |-- calculator_result.html  
|   |-- upload.html  
|   |-- result.html  

Machine learning files are not used in this rule-based version.

## Experts Directory

The system contains an expert verification feature.  
Users can search for a specialist by entering name and serial number.  
Registered experts can log in through the dashboard and manage their information. All expert records are stored in doctors_db.json.

## Calorie and Weight-Loss Safety Calculator

The project also includes a calorie and weight-loss calculator based on the same medical standards used by the detector. It estimates:

- Basal Metabolic Rate  
- Total Daily Energy Expenditure  
- Safe calorie deficit  
- Expected weekly weight-loss  
- Time required to reach a target weight  
- Warnings if the goal is unrealistic

The calculator uses calculator.html and calculator_result.html.

## How to Run

1. Create and activate a virtual environment  
2. Install dependencies using:  
   pip install -r requirements.txt  
3. Start the application using:  
   python app.py  
4. Open the browser at:  
   http://127.0.0.1:5000  

Paste any text into the left panel. The results will appear on the right side with the classification, highlights, and explanations.

## License

MIT License or any license of your choice.
