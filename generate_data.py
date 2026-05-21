import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uuid
import random
import os

# Create directories if they don't exist
os.makedirs('data/raw', exist_ok=True)
os.makedirs('data/processed', exist_ok=True)
os.makedirs('notebooks', exist_ok=True)

np.random.seed(42)
random.seed(42)

print("Libraries loaded and directories created.")

NUM_USERS = 5000
START_DATE = pd.to_datetime('2023-01-01')
END_DATE = pd.to_datetime('2024-06-30')

def random_date(start, end):
    return start + pd.to_timedelta(np.random.randint(0, (end - start).days), unit='D')

# Growth trend: more signups towards the end
days_range = (END_DATE - START_DATE).days
signup_days = np.random.triangular(0, days_range, days_range, size=NUM_USERS)
signup_dates = [START_DATE + timedelta(days=int(d)) for d in signup_days]

user_ids = [str(uuid.uuid4()) for _ in range(NUM_USERS)]
channels = ['organic_search', 'paid_ads', 'referral', 'product_hunt', 'linkedin', 'cold_email']
channel_weights = [0.35, 0.20, 0.15, 0.10, 0.15, 0.05]
acquisition_channel = np.random.choice(channels, size=NUM_USERS, p=channel_weights)

plans = ['free', 'pro', 'team']
plan_weights = [0.70, 0.22, 0.08]
plan_type = np.random.choice(plans, size=NUM_USERS, p=plan_weights)

countries = ['India', 'USA', 'UK', 'Germany', 'Canada', 'Australia', 'Singapore']
country_weights = [0.30, 0.25, 0.15, 0.10, 0.08, 0.07, 0.05]
country = np.random.choice(countries, size=NUM_USERS, p=country_weights)

company_sizes = ['1-10', '11-50', '51-200', '201-1000']
size_weights = [0.40, 0.35, 0.20, 0.05]
company_size = np.random.choice(company_sizes, size=NUM_USERS, p=size_weights)

age_buckets = ['18-24', '25-34', '35-44', '45+']
age_bucket = np.random.choice(age_buckets, size=NUM_USERS, p=[0.20, 0.45, 0.25, 0.10])

# Calculate churn based on rules
is_churned = []
churn_dates = []

for i in range(NUM_USERS):
    p = plan_type[i]
    c = acquisition_channel[i]
    
    base_churn = 0.40 if p == 'free' else 0.15
    
    if c == 'paid_ads':
        base_churn *= 1.2
    elif c == 'referral':
        base_churn *= 0.8
        
    base_churn = min(base_churn, 0.95)
    
    churn = np.random.random() < base_churn
    is_churned.append(churn)
    
    if churn:
        churn_days = np.random.randint(30, 365)
        c_date = signup_dates[i] + timedelta(days=churn_days)
        if c_date > END_DATE:
            c_date = END_DATE
        churn_dates.append(c_date)
    else:
        churn_dates.append(None)

users_df = pd.DataFrame({
    'user_id': user_ids,
    'signup_date': signup_dates,
    'acquisition_channel': acquisition_channel,
    'plan_type': plan_type,
    'country': country,
    'company_size': company_size,
    'is_churned': is_churned,
    'churn_date': churn_dates,
    'age_bucket': age_bucket
})

users_df.to_csv('data/raw/users.csv', index=False)
print(f"Generated users.csv with {len(users_df)} rows.")

events_data = []
event_id = 1

event_types = [
    'signup', 'onboarding_step_1', 'onboarding_step_2', 'onboarding_step_3',
    'first_project_created', 'invited_teammate', 'file_uploaded',
    'dashboard_viewed', 'report_generated', 'integration_connected',
    'upgrade_page_viewed', 'payment_started', 'payment_completed',
    'feature_x_used', 'feature_y_used', 'session_started', 'session_ended'
]

for _, user in users_df.iterrows():
    u_id = user['user_id']
    s_date = user['signup_date']
    plan = user['plan_type']
    end_activity_date = user['churn_date'] if pd.notnull(user['churn_date']) else END_DATE
    
    # Initial session on signup
    session_id = str(uuid.uuid4())
    events_data.append([event_id, u_id, s_date, 'signup', session_id, 'desktop', 0])
    event_id += 1
    
    # Onboarding funnel
    did_step1 = np.random.random() < 0.70
    did_step2 = did_step1 and np.random.random() < 0.714
    did_step3 = did_step2 and np.random.random() < 0.70
    did_project = np.random.random() < 0.40
    
    current_time = s_date + timedelta(minutes=np.random.randint(1, 5))
    
    if did_step1:
        events_data.append([event_id, u_id, current_time, 'onboarding_step_1', session_id, 'desktop', 45])
        event_id += 1
        current_time += timedelta(minutes=np.random.randint(1, 10))
        
    if did_step2:
        events_data.append([event_id, u_id, current_time, 'onboarding_step_2', session_id, 'desktop', 60])
        event_id += 1
        current_time += timedelta(minutes=np.random.randint(1, 10))
        
    if did_step3:
        events_data.append([event_id, u_id, current_time, 'onboarding_step_3', session_id, 'desktop', 30])
        event_id += 1
        current_time += timedelta(minutes=np.random.randint(5, 60))
        
    if did_project:
        events_data.append([event_id, u_id, current_time, 'first_project_created', session_id, 'desktop', 120])
        event_id += 1
    
    # Ongoing usage
    active_days = (end_activity_date - s_date).days
    if active_days > 0:
        num_events = int(np.random.normal(20, 10)) if plan == 'free' else int(np.random.normal(100, 30))
        num_events = max(5, min(num_events, 200)) # cap it to not generate too massive files
        
        event_dates = []
        for _ in range(num_events):
            d_offset = np.random.randint(0, active_days) if active_days > 0 else 0
            event_dates.append(s_date + timedelta(days=d_offset, hours=np.random.randint(9, 18), minutes=np.random.randint(0, 59)))
        event_dates = sorted(event_dates)
        
        for e_date in event_dates:
            if e_date.weekday() >= 5 and np.random.random() < 0.8:
                continue
            
            e_name = np.random.choice([
                'dashboard_viewed', 'file_uploaded', 'feature_x_used', 'feature_y_used', 
                'report_generated', 'session_started', 'integration_connected'
            ], p=[0.3, 0.1, 0.2, 0.2, 0.05, 0.05, 0.1])
            
            device = np.random.choice(['desktop', 'mobile', 'tablet'], p=[0.7, 0.25, 0.05])
            time_spent = np.random.randint(10, 300)
            
            events_data.append([event_id, u_id, e_date, e_name, str(uuid.uuid4()), device, time_spent])
            event_id += 1

events_df = pd.DataFrame(events_data, columns=['event_id', 'user_id', 'event_date', 'event_name', 'session_id', 'device_type', 'time_spent_seconds'])
events_df.to_csv('data/raw/events.csv', index=False)
print(f"Generated events.csv with {len(events_df)} rows.")

subs_data = []
for _, user in users_df[users_df['plan_type'].isin(['pro', 'team'])].iterrows():
    u_id = user['user_id']
    plan = user['plan_type']
    start_date = user['signup_date'] + timedelta(days=np.random.randint(0, 30))
    end_date = user['churn_date']
    
    monthly_revenue = 29 if plan == 'pro' else 99
    payment_method = np.random.choice(['credit_card', 'upi', 'paypal'], p=[0.7, 0.1, 0.2])
    billing_cycle = np.random.choice(['monthly', 'annual'], p=[0.8, 0.2])
    
    subs_data.append([
        str(uuid.uuid4()), u_id, plan, start_date, end_date, monthly_revenue, payment_method, billing_cycle
    ])

subs_df = pd.DataFrame(subs_data, columns=['subscription_id', 'user_id', 'plan', 'start_date', 'end_date', 'monthly_revenue', 'payment_method', 'billing_cycle'])
subs_df.to_csv('data/raw/subscriptions.csv', index=False)
print(f"Generated subscriptions.csv with {len(subs_df)} rows.")

tickets_data = []

for _, user in users_df.iterrows():
    u_id = user['user_id']
    is_churned = user['is_churned']
    s_date = user['signup_date']
    
    ticket_prob = 0.4 if is_churned else 0.1
    
    if np.random.random() < ticket_prob:
        num_tickets = np.random.randint(1, 4)
        for _ in range(num_tickets):
            t_date = s_date + timedelta(days=np.random.randint(1, max(2, (END_DATE - s_date).days)))
            category = np.random.choice(['billing', 'bug_report', 'feature_request', 'onboarding_help', 'cancellation'])
            
            if is_churned and np.random.random() < 0.6:
                priority = 'high'
                resolved = False
                res_days = None
            else:
                priority = np.random.choice(['low', 'medium', 'high'], p=[0.5, 0.3, 0.2])
                resolved = True
                res_days = np.random.randint(1, 10)
                
            tickets_data.append([str(uuid.uuid4()), u_id, t_date, category, priority, resolved, res_days])

tickets_df = pd.DataFrame(tickets_data, columns=['ticket_id', 'user_id', 'created_date', 'category', 'priority', 'resolved', 'resolution_days'])
tickets_df.to_csv('data/raw/support_tickets.csv', index=False)
print(f"Generated support_tickets.csv with {len(tickets_df)} rows.")

print("All data generated successfully.")
