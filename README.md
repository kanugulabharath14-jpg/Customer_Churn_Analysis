# Customer Churn Analysis

## Project overview
This project explores the IBM Telco Customer Churn dataset to identify patterns associated with customers leaving a telecommunications service.

## Features
- Loads and validates the local CSV dataset.
- Checks dataset size, missing values, duplicates, and numeric statistics.
- Calculates overall churn and churn by contract type.
- Compares customer tenure and monthly charges by churn status.
- Generates four charts and a text summary.

## Project structure
```text
Customer_Churn/
├── data/
│   └── Telco-Customer-Churn.csv
├── notebooks/
│   └── Customer_Churn_Analysis.ipynb
├── outputs/
├── customer_churn_analysis.py
├── requirements.txt
└── README.md
```

## Setup and execution
Open a terminal in this project folder and run:

```bash
python -m pip install -r requirements.txt
python customer_churn_analysis.py
```

The script reads `data/Telco-Customer-Churn.csv` and saves the generated charts and `analysis_summary.txt` in `outputs/`.

To use the notebook, open `notebooks/Customer_Churn_Analysis.ipynb` in VS Code or Jupyter and run its cells from top to bottom.

## Note
The findings describe associations in this dataset. They do not prove that any one factor causes customer churn.
