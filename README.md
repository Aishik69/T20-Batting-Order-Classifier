# T20 Cricket Batting Role Classifier 🏏

## Overview
This machine learning project predicts the ideal batting position (Top Order, Middle Order, Lower Order, or Tailender) of T20 international cricketers based entirely on their career statistics. 

By utilizing advanced feature engineering and a Stacked Ensemble modeling approach, this classifier successfully maps complex player profiles, including difficult "borderline" cases like bowling all-rounders, achieving an overall accuracy of **96.23%**.

## The Data
Data was scraped from ESPNcricinfo using Selenium and BeautifulSoup. Features were engineered to focus on per-inning performance rather than absolute career totals to normalize player experience levels:
* Runs Per Inning
* Balls Faced Per Inning
* Boundary Percentage
* Career Strike Rate & Average

## Machine Learning Architecture
A **Stacking Ensemble Classifier** was utilized to maximize accuracy, consisting of two levels:
* **Level 0 (Base Learners):** SVM, Random Forest, Decision Tree, AdaBoost, Gradient Boost, and XGBoost.
* **Level 1 (Meta-Learner):** Logistic Regression.

This architecture allowed the model to overcome the weaknesses of individual algorithms (e.g., SVM struggling with the "Lower Order" class) by learning which models to trust for specific player archetypes.

## Results & Evaluation
* **Overall Accuracy:** 96.23%
* **Precision:** 96.60%
* **F1-Score:** 96.22%
* The model achieved a 98% F1-score on the highly blended "Lower Order" class and 100% precision on "Tailenders".

## Technologies Used
* Python, Pandas, NumPy
* Scikit-Learn, XGBoost
* Selenium, BeautifulSoup4 (for web scraping)
