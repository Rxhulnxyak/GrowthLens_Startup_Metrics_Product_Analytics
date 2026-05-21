# Power BI Dashboard Blueprint: GrowthLens

This blueprint provides exact instructions to build the GrowthLens Startup Metrics Dashboard in Power BI, mapping to the processed CSVs (`users.csv`, `events.csv`, `subscriptions.csv`).

## Global Setup

1. **Get Data**: Import `users.csv`, `events.csv`, and `subscriptions.csv`.
2. **Relationships**:
   - `users[user_id]` (1) -> `events[user_id]` (*)
   - `users[user_id]` (1) -> `subscriptions[user_id]` (*)
3. **Date Table**: Create a standard DAX Date table and link to `events[event_date]`, `users[signup_date]`, and `subscriptions[start_date]`.

---

## Page 1: Executive Dashboard

**Goal**: High-level snapshot of startup health.

### DAX Measures

```dax
MAU = CALCULATE(DISTINCTCOUNT(events[user_id]), 
      DATESINPERIOD(events[event_date], LASTDATE(events[event_date]), -30, DAY))

DAU = CALCULATE(DISTINCTCOUNT(events[user_id]), 
      DATESINPERIOD(events[event_date], LASTDATE(events[event_date]), -1, DAY))

Stickiness = DIVIDE([DAU], [MAU])

MRR = SUMX(FILTER(subscriptions, subscriptions[end_date] = BLANK()), subscriptions[monthly_revenue])

Churn Rate = DIVIDE(CALCULATE(COUNTROWS(users), users[is_churned] = TRUE()), COUNTROWS(users))

Activation Rate = DIVIDE(
    CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "first_project_created"),
    DISTINCTCOUNT(users[user_id])
)
```

### Visuals
1. **5 KPI Cards**: Place MAU, MRR, Churn Rate, Activation Rate, and Stickiness horizontally across the top.
2. **Line Chart**: 
   - Axis: Month (from Date table)
   - Values: MAU
   - Title: "MAU Trend"
3. **Clustered Bar Chart**:
   - Axis: `users[acquisition_channel]`
   - Values: Count of `user_id`
   - Title: "New Users by Channel"
4. **Slicers**: 
   - Date range slider
   - Dropdown: `users[country]`
   - Dropdown: `users[plan_type]`

---

## Page 2: Funnel Analysis

**Goal**: Identify onboarding drop-offs.

### DAX Measures

```dax
Signup Count = DISTINCTCOUNT(users[user_id])

Onboarding Step 1 = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "onboarding_step_1")
Onboarding Step 2 = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "onboarding_step_2")
Onboarding Step 3 = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "onboarding_step_3")
First Project = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "first_project_created")
Invited Teammate = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "invited_teammate")
Paid = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "payment_completed")
```

### Visuals
1. **Funnel Chart**:
   - Values: Place the DAX measures above in order (Signup -> Step 1 -> ... -> Paid).
   - Data labels: Show value and % of first.
2. **100% Stacked Bar Chart**:
   - Axis: `users[device_type]` (merge from events if needed)
   - Values: Drop-off count (Signups - First Project)
3. **Matrix Table**:
   - Rows: Funnel Stages
   - Columns: Stage Conversion Rate (%)

---

## Page 3: Retention Heatmap

**Goal**: Cohort behavior over time.

### DAX Measures

```dax
Cohort Month = FORMAT(users[signup_date], "YYYY-MM")

Month Number = DATEDIFF(MIN(users[signup_date]), MIN(events[event_date]), MONTH)

Retention Rate = DIVIDE(
    CALCULATE(DISTINCTCOUNT(events[user_id])),
    CALCULATE(DISTINCTCOUNT(users[user_id]), ALLEXCEPT(users, users[cohort_month]))
)
```

### Visuals
1. **Matrix Visual (Heatmap)**:
   - Rows: `Cohort Month`
   - Columns: `Month Number` (0 to 12)
   - Values: `Retention Rate`
   - **Conditional Formatting**: Background color on `Retention Rate` (Green = High, Red = Low).

---

## Page 4: Revenue Intelligence

**Goal**: Financial health and MRR bridge.

### DAX Measures

```dax
New MRR = CALCULATE([MRR], DATESBETWEEN(subscriptions[start_date], STARTOFMONTH(Date[Date]), ENDOFMONTH(Date[Date])))

Churned MRR = SUMX(FILTER(subscriptions, subscriptions[end_date] >= STARTOFMONTH(Date[Date]) && subscriptions[end_date] <= ENDOFMONTH(Date[Date])), subscriptions[monthly_revenue]) * -1

Net MRR Growth = [New MRR] + [Churned MRR]

Average MRR per user = DIVIDE([MRR], CALCULATE(DISTINCTCOUNT(subscriptions[user_id]), subscriptions[end_date] = BLANK()))

LTV = DIVIDE([Average MRR per user], [Churn Rate])
```

### Visuals
1. **Waterfall Chart**:
   - Category: Month
   - Breakdown: New MRR / Churned MRR
   - Y-Axis: Net MRR Growth
2. **Clustered Bar Chart**:
   - Axis: `users[plan_type]`
   - Values: `LTV`
3. **Scatter Chart**:
   - X-Axis: CAC (hardcoded or joined from manual table)
   - Y-Axis: `LTV`
   - Details: `users[acquisition_channel]`

---

## Page 5: Growth Diagnostics

**Goal**: actionable alerts and PM segmentation.

### Visuals
1. **Stacked Column Chart (Growth Accounting)**:
   - X-Axis: Month
   - Legend: User Segment (New, Retained, Resurrected, Churned) - requires a derived table in Power Query.
2. **Line Chart**:
   - X-Axis: Week
   - Y-Axis: North Star Metric (Weekly First Projects)
3. **Table (At-Risk Users)**:
   - Columns: `user_id`, `plan_type`, `monthly_revenue`, `last_active_date`
   - Filter: `is_churned = FALSE` and `last_active_date < (TODAY - 14)`
4. **Card Visual**: Number of diagnostic alerts triggered (Count of users in at-risk table).
