-- 1. DAU for the last 30 days
SELECT 
    DATE(event_date) AS active_date, 
    COUNT(DISTINCT user_id) AS dau 
FROM events 
WHERE event_date >= CURRENT_DATE - INTERVAL '30 days' 
GROUP BY DATE(event_date) 
ORDER BY active_date;

-- 2. MAU for each month
SELECT 
    DATE_TRUNC('month', event_date) AS month, 
    COUNT(DISTINCT user_id) AS mau 
FROM events 
GROUP BY DATE_TRUNC('month', event_date) 
ORDER BY month;

-- 3. DAU/MAU stickiness ratio per month
WITH dau_cte AS (
    SELECT DATE_TRUNC('month', event_date) AS month, 
           COUNT(DISTINCT user_id) AS daily_users 
    FROM events 
    GROUP BY DATE(event_date), DATE_TRUNC('month', event_date)
),
avg_dau AS (
    SELECT month, AVG(daily_users) AS avg_dau 
    FROM dau_cte 
    GROUP BY month
),
mau_cte AS (
    SELECT DATE_TRUNC('month', event_date) AS month, 
           COUNT(DISTINCT user_id) AS mau 
    FROM events 
    GROUP BY DATE_TRUNC('month', event_date)
)
SELECT a.month, a.avg_dau, m.mau, (a.avg_dau / m.mau) * 100 AS stickiness_pct
FROM avg_dau a
JOIN mau_cte m ON a.month = m.month
ORDER BY a.month;

-- 4. New user signups per month with MoM growth rate
WITH signups AS (
    SELECT DATE_TRUNC('month', signup_date) AS month, 
           COUNT(user_id) AS new_users 
    FROM users 
    GROUP BY DATE_TRUNC('month', signup_date)
)
SELECT month, new_users,
       LAG(new_users) OVER(ORDER BY month) AS prev_month_users,
       ((new_users - LAG(new_users) OVER(ORDER BY month)) * 100.0 / LAG(new_users) OVER(ORDER BY month)) AS mom_growth_pct
FROM signups
ORDER BY month;

-- 5. Activation funnel — count of users reaching each event stage
SELECT event_name, COUNT(DISTINCT user_id) AS users_reached
FROM events
WHERE event_name IN ('signup', 'onboarding_step_1', 'onboarding_step_2', 'onboarding_step_3', 'first_project_created')
GROUP BY event_name
ORDER BY users_reached DESC;

-- 6. Conversion rate from free to paid
WITH total_users AS (
    SELECT COUNT(user_id) AS total FROM users
),
paid_users AS (
    SELECT COUNT(DISTINCT user_id) AS paid FROM subscriptions
)
SELECT paid, total, (paid * 100.0 / total) AS conversion_rate
FROM paid_users CROSS JOIN total_users;

-- 7. Average days between signup and first payment
WITH first_payments AS (
    SELECT user_id, MIN(start_date) AS first_pay_date 
    FROM subscriptions 
    GROUP BY user_id
)
SELECT AVG(EXTRACT(DAY FROM (f.first_pay_date - u.signup_date))) AS avg_days_to_convert
FROM first_payments f
JOIN users u ON f.user_id = u.user_id;

-- 8. Monthly churn rate calculation
WITH active_start AS (
    SELECT DATE_TRUNC('month', signup_date) AS month, COUNT(user_id) AS active_users
    FROM users 
    WHERE churn_date IS NULL OR churn_date >= DATE_TRUNC('month', signup_date) + INTERVAL '1 month'
    GROUP BY DATE_TRUNC('month', signup_date)
),
churned_in_month AS (
    SELECT DATE_TRUNC('month', churn_date) AS month, COUNT(user_id) AS churned_users
    FROM users 
    WHERE is_churned = TRUE 
    GROUP BY DATE_TRUNC('month', churn_date)
)
SELECT a.month, a.active_users, COALESCE(c.churned_users, 0) AS churned,
       (COALESCE(c.churned_users, 0) * 100.0 / a.active_users) AS churn_rate
FROM active_start a
LEFT JOIN churned_in_month c ON a.month = c.month
ORDER BY a.month;

-- 9. MRR per month
-- Approximate active subscriptions per month
SELECT DATE_TRUNC('month', start_date) AS month,
       SUM(monthly_revenue) AS mrr
FROM subscriptions
WHERE end_date IS NULL OR end_date > CURRENT_DATE
GROUP BY DATE_TRUNC('month', start_date)
ORDER BY month;

-- 10. Top 5 acquisition channels by conversion rate to paid
WITH channel_users AS (
    SELECT acquisition_channel, COUNT(user_id) AS total_users 
    FROM users GROUP BY acquisition_channel
),
channel_paid AS (
    SELECT u.acquisition_channel, COUNT(DISTINCT s.user_id) AS paid_users
    FROM users u JOIN subscriptions s ON u.user_id = s.user_id
    GROUP BY u.acquisition_channel
)
SELECT c.acquisition_channel, c.total_users, COALESCE(p.paid_users, 0) AS paid_users,
       (COALESCE(p.paid_users, 0) * 100.0 / c.total_users) AS conversion_rate
FROM channel_users c
LEFT JOIN channel_paid p ON c.acquisition_channel = p.acquisition_channel
ORDER BY conversion_rate DESC
LIMIT 5;

-- 11. Cohort retention (M0, M1, M3)
WITH cohorts AS (
    SELECT user_id, DATE_TRUNC('month', signup_date) AS cohort_month
    FROM users
),
active_months AS (
    SELECT DISTINCT e.user_id, c.cohort_month,
           EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', e.event_date), c.cohort_month)) AS months_since_signup
    FROM events e
    JOIN cohorts c ON e.user_id = c.user_id
)
SELECT cohort_month,
       COUNT(DISTINCT CASE WHEN months_since_signup = 0 THEN user_id END) AS m0_users,
       COUNT(DISTINCT CASE WHEN months_since_signup = 1 THEN user_id END) AS m1_users,
       COUNT(DISTINCT CASE WHEN months_since_signup = 3 THEN user_id END) AS m3_users
FROM active_months
GROUP BY cohort_month
ORDER BY cohort_month;

-- 12. Users who viewed upgrade page but never converted
WITH upgraded AS (
    SELECT DISTINCT user_id FROM events WHERE event_name = 'payment_completed'
)
SELECT u.user_id, u.signup_date
FROM events e
JOIN users u ON e.user_id = u.user_id
WHERE e.event_name = 'upgrade_page_viewed' 
  AND u.user_id NOT IN (SELECT user_id FROM upgraded);

-- 13. Power users — >50 events in last 30 days
SELECT user_id, COUNT(event_id) AS event_count
FROM events
WHERE event_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY user_id
HAVING COUNT(event_id) > 50
ORDER BY event_count DESC;

-- 14. Revenue at risk (active paid haven't logged in for 14+ days)
WITH last_login AS (
    SELECT user_id, MAX(event_date) AS last_active_date
    FROM events
    GROUP BY user_id
)
SELECT s.user_id, s.monthly_revenue, l.last_active_date
FROM subscriptions s
JOIN last_login l ON s.user_id = l.user_id
WHERE s.end_date IS NULL 
  AND l.last_active_date < CURRENT_DATE - INTERVAL '14 days';

-- 15. Feature adoption rates
WITH total AS (SELECT COUNT(user_id) AS total_users FROM users)
SELECT event_name AS feature, COUNT(DISTINCT user_id) AS unique_users,
       (COUNT(DISTINCT user_id) * 100.0 / (SELECT total_users FROM total)) AS adoption_rate
FROM events
WHERE event_name IN ('integration_connected', 'report_generated', 'invited_teammate')
GROUP BY event_name;

-- 16. Support ticket impact (churn rate for users with vs without tickets)
WITH users_tickets AS (
    SELECT u.user_id, u.is_churned,
           CASE WHEN t.ticket_id IS NOT NULL THEN 'Has Tickets' ELSE 'No Tickets' END AS ticket_status
    FROM users u
    LEFT JOIN support_tickets t ON u.user_id = t.user_id
)
SELECT ticket_status, 
       COUNT(DISTINCT user_id) AS total, 
       SUM(CASE WHEN is_churned THEN 1 ELSE 0 END) AS churned,
       (SUM(CASE WHEN is_churned THEN 1 ELSE 0 END) * 100.0 / COUNT(DISTINCT user_id)) AS churn_rate
FROM users_tickets
GROUP BY ticket_status;

-- 17. Channel LTV
SELECT u.acquisition_channel, AVG(s.monthly_revenue) AS avg_monthly_rev_per_sub
FROM users u
JOIN subscriptions s ON u.user_id = s.user_id
GROUP BY u.acquisition_channel
ORDER BY avg_monthly_rev_per_sub DESC;

-- 18. Resurrection rate
-- Users inactive for 30+ days then came back. Approximated using gap analysis.
WITH session_gaps AS (
    SELECT user_id, event_date,
           LAG(event_date) OVER(PARTITION BY user_id ORDER BY event_date) AS prev_event_date
    FROM events
)
SELECT COUNT(DISTINCT user_id) AS resurrected_users
FROM session_gaps
WHERE EXTRACT(DAY FROM (event_date - prev_event_date)) > 30;

-- 19. Engagement by device type
WITH session_events AS (
    SELECT device_type, session_id, COUNT(event_id) AS events_per_session
    FROM events
    GROUP BY device_type, session_id
)
SELECT device_type, AVG(events_per_session) AS avg_events_per_session
FROM session_events
GROUP BY device_type;

-- 20. North Star Metric (weekly projects_created by active users)
SELECT DATE_TRUNC('week', event_date) AS week,
       COUNT(DISTINCT user_id) AS active_project_creators
FROM events
WHERE event_name = 'first_project_created'
GROUP BY DATE_TRUNC('week', event_date)
ORDER BY week;
