# 🏥 StaffSense

### AI-based hospital staffing and workforce planning

StaffSense is a hospital staffing application that uses machine learning to predict patient demand, identify staffing shortages, and recommend suitable staff members when additional support is needed.

The idea came from an **AI-based hospital staffing problem statement listed on the AICTE Internship Portal**. I wanted to take the problem beyond just predicting demand and create a small working system that could also help with the staffing decision that comes after a shortage is detected.

## 🌐 Live Demo

**[Try StaffSense →](https://staffsense-ai.streamlit.app/)**

---

## 💡 What does StaffSense do?

Staffing requirements can change depending on the ward, shift, and number of patients. If patient demand suddenly increases, a hospital may not have enough staff scheduled for that shift.

StaffSense handles this in three steps:

**Predict → Detect → Recommend**

### 🔮 Predict

A machine-learning model predicts the expected number of patients for a particular ward and shift using patterns in historical hospital census data.

### 🚨 Detect

The predicted patient count is converted into a required staffing level and compared with the number of staff already scheduled.

If the required number is higher, the system flags a staffing shortage.

### 👥 Recommend

Once a shortage is found, StaffSense looks at available staff and ranks suitable people based on factors such as:

* Ward skill match
* Current workload
* Overtime risk
* Consecutive shifts
* Recent call-ins
* Availability

The system also provides a reason for each recommendation, rather than only giving a score.

---

## 📊 Dashboard

StaffSense has an interactive Streamlit dashboard where the staffing situation can be explored by ward, shift, and date.

It includes:

* Predicted patient count
* Required staff
* Scheduled staff
* Staffing gaps
* Staff recommendations
* Recommendation reasons
* Patient-demand trends
* Ward-wise staffing overview
* Surge simulation

### Dashboard Screenshots

<table>
  <tr>
    <td><img src="screenshots/1.png" width="100%"></td>
    <td><img src="screenshots/2.png" width="100%"></td>
  </tr>
  <tr>
    <td><img src="screenshots/3.png" width="100%"></td>
    <td><img src="screenshots/4.png" width="100%"></td>
  </tr>
</table>

---

## 📈 Patient Demand Forecasting

The forecasting model learns patterns from hospital census data and predicts patient demand for different wards and shifts.

For the current prototype:

* **Training rows:** 1,668
* **Testing rows:** 408
* **Mean Absolute Error:** 3.52 patients
* **R² Score:** 0.89

The model is used as the first stage of the staffing pipeline. The final staffing recommendations are generated separately using explainable rules.

---

## 👥 Fair Staff Recommendations

One of the main ideas behind StaffSense is that identifying a shortage is only half the problem.

If a ward is short by two people, someone still has to decide **who should be called in or reassigned**.

StaffSense ranks available employees by considering their workload and suitability instead of simply selecting the first available person.

For example, a recommendation might be explained as:

> Matching ward skill, low weekly workload, and not recently called in.

This makes the recommendations easier to understand and helps avoid repeatedly placing additional workload on the same employees.

The final decision is always left to the hospital administrator.

---

## 🚨 Surge Simulation

The dashboard includes a surge simulator that allows patient demand to be increased manually.

This makes it possible to see how a sudden increase in patients affects:

**Patient demand → Required staff → Staffing gap → Staff recommendations**

It can be used to demonstrate situations where a ward suddenly experiences higher demand than expected.

---

## 🏥 Wards and Shifts

The current prototype includes four wards:

| Ward      | Shifts                  |
| --------- | ----------------------- |
| Emergency | Morning, Evening, Night |
| ICU       | Morning, Evening, Night |
| General   | Morning, Evening, Night |
| Maternity | Morning, Evening, Night |

---

## 🧠 How the System Works

```text
Hospital Census Data
        ↓
Patient Demand Forecast
        ↓
Required Staff Calculation
        ↓
Compare Required vs Scheduled Staff
        ↓
     Staffing Gap?
       ↙       ↘
     No          Yes
     ↓            ↓
 Adequate     Find Available Staff
                   ↓
            Rank Candidates
                   ↓
         Explain Recommendation
```

---

## 🛠️ Tech Stack

**Languages & Data**

* Python
* Pandas
* NumPy

**Machine Learning**

* Scikit-learn
* Predictive Modelling

**Dashboard & Visualisation**

* Streamlit
* Plotly

**Version Control**

* Git
* GitHub

---

## 📁 Project Structure

```text
StaffSense/
│
├── app.py
├── generate_data.py
├── train_model.py
├── detect_gaps.py
├── recommend_staff.py
├── evaluate_model.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── hospital_census.csv
│   ├── staff_roster.csv
│   ├── forecast_results.csv
│   ├── staffing_gaps.csv
│   ├── staff_recommendations.csv
│   └── ...
│
├── models/
│   └── patient_demand_model.pkl
│
├── screenshots/
│   ├── 1.png
│   ├── 2.png
│   ├── 3.png
│   └── 4.png
│
└── .streamlit/
    └── config.toml
```

---

## ▶️ Run Locally

Clone the repository:

```bash
git clone https://github.com/Yashika051/StaffSense.git
cd StaffSense
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

---

## 📊 Prototype Results

The complete pipeline currently works from prediction to recommendation:

* **408** forecast cases tested
* **209** potential staffing shortages detected
* **356** staff recommendations generated
* **0** unfilled shortage cases after the recommendation stage

These results are based on the synthetic dataset created for the prototype.

---

## 📌 Data Disclaimer

StaffSense uses **synthetic hospital data created specifically for this project**.

No real patient or employee information is used.

The system is a prototype and is intended to demonstrate the concept of AI-assisted workforce planning. Its recommendations should not be used for real-world staffing decisions without proper validation and human oversight.

---

## 🎯 Project Context

StaffSense was developed as my solution to an **Artificially Intelligent Hospital Staffing Solutions** problem statement from the **AICTE Internship Portal**.

The project focuses on combining machine learning with simple, explainable decision-making rather than trying to make the entire staffing process a black box.

---

## 🔗 Links

🌐 **Live Application:** [staffsense-ai.streamlit.app](https://staffsense-ai.streamlit.app/)

💻 **GitHub Repository:** [Yashika051/StaffSense](https://github.com/Yashika051/StaffSense)

---

### Made with Python, Machine Learning & Streamlit 🏥
