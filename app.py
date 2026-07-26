from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# ---------------- LOAD DATA ----------------
df = pd.read_csv("data.csv")

df.rename(columns={
    'city': 'location',
    'pm2.5': 'pm25',
    'pm10': 'rspm'
}, inplace=True)

df['date'] = pd.to_datetime(df['date'], errors='coerce', dayfirst=True)
df['location'] = df['location'].astype(str).str.strip().str.lower()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("home.html")

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    avg_aqi = int(df['aqi'].mean())
    max_city = df.loc[df['aqi'].idxmax()]['location'].title()
    min_city = df.loc[df['aqi'].idxmin()]['location'].title()

    total_cities = df['location'].nunique()
    total_records = len(df)
    severe_days = len(df[df['aqi'] > 300])

    # ---------------- TOP 5 POLLUTED ----------------
    top_polluted = (
        df.groupby('location')['aqi']
        .mean()
        .sort_values(ascending=False)
        .head(5)
    )

    # ---------------- TOP 5 CLEAN ----------------
    top_clean = (
        df.groupby('location')['aqi']
        .mean()
        .sort_values(ascending=True)
        .head(5)
    )

    # ---------------- AQI CATEGORY DISTRIBUTION ----------------
    category_data = df['aqi_category'].value_counts()

    return render_template(
        "dashboard.html",
        avg_aqi=avg_aqi,
        max_city=max_city,
        min_city=min_city,
        total_cities=total_cities,
        total_records=total_records,
        severe_days=severe_days,

        top_polluted_labels=list(top_polluted.index),
        top_polluted_values=list(top_polluted.values),

        top_clean_labels=list(top_clean.index),
        top_clean_values=list(top_clean.values),

        category_labels=list(category_data.index),
        category_values=list(category_data.values)
    )

# ---------------- ANALYZE PAGE ----------------
@app.route('/analyze')
def analyze():
    return render_template("analyze.html",
        prediction_text="",
        pm25=0, pm10=0, no2=0, so2=0,
        category="", color="black"
    )

# ---------------- ANALYZE RESULT ----------------
@app.route('/predict', methods=['POST'])
def predict():

    city = request.form.get('city', '').strip().lower()
    user_date = request.form.get('date', '')

    date = pd.to_datetime(user_date, errors='coerce', dayfirst=True)

    if pd.isna(date):
        return render_template("analyze.html",
            prediction_text="Invalid Date ❌",
            pm25=0, pm10=0, no2=0, so2=0,
            category="", color="black"
        )

    data = df[(df['location'] == city) & (df['date'].dt.date == date.date())]

    if data.empty:
        return render_template("analyze.html",
            prediction_text="No data found ❌",
            pm25=0, pm10=0, no2=0, so2=0,
            category="", color="black"
        )

    row = data.iloc[0]

    aqi = int(row['aqi'])

    if aqi <= 100:
        color = "green"
    elif aqi <= 200:
        color = "orange"
    else:
        color = "red"

    return render_template("analyze.html",
        prediction_text=f"{city.title()} AQI : {aqi}",
        pm25=int(row['pm25']),
        pm10=int(row['rspm']),
        no2=int(row['no2']),
        so2=int(row['so2']),
        category=row['aqi_category'],
        color=color
    )

# ---------------- COMPARE PAGE ----------------
@app.route('/compare')
def compare_page():
    return render_template("compare.html",
        compare_text="",
        city1="City 1",
        city2="City 2",
        aqi1=0,
        aqi2=0,
        winner="",
        difference=0
    )

# ---------------- COMPARE RESULT ----------------
@app.route('/compare', methods=['POST'])
def compare():

    city1 = request.form.get('city1', '').strip().lower()
    city2 = request.form.get('city2', '').strip().lower()
    user_date = request.form.get('date', '')

    date = pd.to_datetime(user_date, errors='coerce', dayfirst=True)

    if pd.isna(date):
        return render_template("compare.html",
            compare_text="Invalid Date ❌",
            city1="", city2="",
            aqi1=0, aqi2=0,
            winner="", difference=0
        )

    d1 = df[(df['location'] == city1) & (df['date'].dt.date == date.date())]
    d2 = df[(df['location'] == city2) & (df['date'].dt.date == date.date())]

    if d1.empty or d2.empty:
        return render_template("compare.html",
            compare_text="Data not found ❌",
            city1=city1.title(),
            city2=city2.title(),
            aqi1=0, aqi2=0,
            winner="", difference=0
        )

    aqi1 = int(d1.iloc[0]['aqi'])
    aqi2 = int(d2.iloc[0]['aqi'])

    winner = city1.title() if aqi1 < aqi2 else city2.title() if aqi2 < aqi1 else "Both Equal"

    return render_template("compare.html",
        compare_text="Comparison Result",
        city1=city1.title(),
        city2=city2.title(),
        aqi1=aqi1,
        aqi2=aqi2,
        winner=winner,
        difference=abs(aqi1 - aqi2)
    )

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)