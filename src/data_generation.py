"""
Zomato PM Case Study — Synthetic Data Generation
=================================================
Generates behaviorally realistic synthetic data for portfolio analysis.

⚠ SYNTHETIC DATA DISCLAIMER:
This dataset is created for portfolio analysis purposes only.
It does NOT represent Zomato's internal data.

Usage:
    python src/data_generation.py

Output:
    data/users.csv        (5,000 users)
    data/orders.csv       (~50,000 orders over a 4-month window, Sep-Dec 2025)
    data/restaurants.csv  (500 restaurants)
    data/sessions.csv     (100,000 app sessions, independent sample)
    data/experiments.csv  (simulated 4-week A/B test, all 5,000 users)

HOW TO READ THIS DATA
---------------------
Every behavioural pattern in these files was put there on purpose by the
assumptions listed in the ASSUMPTIONS block below. The SQL analysis therefore
*recovers* these assumptions; it does not discover new facts about Zomato.
The point of the dataset is to show the analysis workflow (funnel, segments,
unit economics, experiment readout) end to end, not to prove a hypothesis.
In particular, the choice-overload hypothesis is NOT modelled here: it can
only be tested with a real experiment (see docs/experiment.md).
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# ============================================================
# ASSUMPTIONS (every behavioural effect in the data comes from here)
# ============================================================
ORDER_WINDOW_START = datetime(2025, 9, 1)   # 4-month window -> "orders per month" = orders / 4
ORDER_WINDOW_MONTHS = 4

# A1. Monthly order frequency by segment (uniform range per user)
SEGMENT_MONTHLY_FREQ = {
    'Heavy': (4.0, 8.0), 'Occasional': (1.0, 3.0), 'Discount-Driven': (2.0, 4.0),
    'Premium': (3.0, 6.0), 'Churn-Risk': (0.1, 0.8), 'New': (0.5, 2.0),
}
# A2. User basket size (AOV) by segment; order value blends user AOV (60%) and restaurant AOV (40%)
SEGMENT_AOV = {
    'Heavy': (350, 500), 'Occasional': (300, 450), 'Discount-Driven': (200, 350),
    'Premium': (500, 800), 'Churn-Risk': (250, 400), 'New': (280, 420),
}
# A3. Discount dependency (share of orders where the user expects a discount)
SEGMENT_DISCOUNT_DEPENDENCY = {
    'Heavy': (0.10, 0.30), 'Occasional': (0.15, 0.45), 'Discount-Driven': (0.65, 0.95),
    'Premium': (0.00, 0.15), 'Churn-Risk': (0.25, 0.60), 'New': (0.25, 0.60),
}
# A4. Retention: P(active) falls with discount dependency (industry pattern, assumed)
SEGMENT_BASE_ACTIVE = {
    'Heavy': 0.97, 'Occasional': 0.80, 'Discount-Driven': 0.68,
    'Premium': 0.95, 'Churn-Risk': 0.35, 'New': 0.75,
}
DISCOUNT_RETENTION_PENALTY = 0.45      # P(active) -= 0.45 * discount_dependency
# A5. 30-day repeat propensity by segment (added to a rating/ETA-driven base)
SEGMENT_REPEAT_BOOST = {
    'Heavy': 0.25, 'Occasional': 0.0, 'Discount-Driven': -0.05,
    'Premium': 0.15, 'Churn-Risk': -0.20, 'New': -0.05,
}
# A6. Session funnel: users with a clear intent click and convert more often
INTENT_MEAN_CLICKS = {
    'specific_restaurant': 1.9, 'specific_dish': 1.6, 'cuisine_browse': 1.4,
    'vague_craving': 1.0, 'reorder': 2.2, 'deal_hunting': 1.3, 'exploration': 1.1,
}
INTENT_CART_RATE = {   # P(cart | viewed a menu)
    'specific_restaurant': 0.52, 'specific_dish': 0.48, 'cuisine_browse': 0.42,
    'vague_craving': 0.32, 'reorder': 0.60, 'deal_hunting': 0.40, 'exploration': 0.35,
}
# A7. Experiment: TMZ lifts order rate for users without strong habits; ~neutral for heavy users
EXPERIMENT_LIFT = {
    'Heavy': 0.00, 'Occasional': 0.08, 'Discount-Driven': 0.02,
    'Premium': 0.01, 'Churn-Risk': 0.05, 'New': 0.06,
}

# Output directory
# Set TMZ_DATA_DIR to write somewhere else (the reproducibility test uses this)
OUTPUT_DIR = os.environ.get('TMZ_DATA_DIR') or os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# CONFIGURATION
# ============================================================
NUM_USERS = 5000
NUM_RESTAURANTS = 500
NUM_SESSIONS = 100000

CITIES = ['Delhi NCR', 'Mumbai', 'Bangalore', 'Hyderabad', 'Pune', 'Chennai', 'Kolkata', 'Jaipur', 'Ahmedabad', 'Lucknow']
CUISINES = ['North Indian', 'South Indian', 'Chinese', 'Italian', 'Japanese', 'Mexican', 'Burgers', 'Pizza', 'Biryani', 'Desserts',
            'Continental', 'Thai', 'Korean', 'Street Food', 'Healthy Bowls', 'Wraps & Rolls', 'Cafe', 'Bakery']
SEGMENTS = ['Heavy', 'Occasional', 'Discount-Driven', 'Premium', 'Churn-Risk', 'New']
SEGMENT_WEIGHTS = [0.10, 0.36, 0.16, 0.08, 0.18, 0.12]
CHANNELS = ['Organic', 'Paid Search', 'Social Media', 'Referral', 'App Store', 'Offline']
AGE_BANDS = ['18-24', '25-30', '31-35', '36-45', '46+']
PRICE_SEGMENTS = ['Budget', 'Mid-Range', 'Premium']
INTENTS = ['specific_restaurant', 'specific_dish', 'cuisine_browse', 'vague_craving', 'reorder', 'deal_hunting', 'exploration']


CUISINE_NAME_WORDS = {
    'North Indian': ['Dhaba', 'Tandoor', 'Rasoi', 'Punjab Kitchen'], 'South Indian': ['Dosa Corner', 'Idli House', 'Udupi', 'Tiffin Room'],
    'Chinese': ['Wok', 'Dragon', 'Noodle House', 'Chopsticks'], 'Italian': ['Trattoria', 'Pasta Bar', 'Osteria'],
    'Japanese': ['Sushi Bar', 'Ramen House', 'Izakaya'], 'Mexican': ['Taqueria', 'Burrito Co', 'Cantina'],
    'Burgers': ['Burger Joint', 'Patty Shack', 'Grill'], 'Pizza': ['Pizzeria', 'Slice', 'Oven'],
    'Biryani': ['Biryani House', 'Handi', 'Dum Pukht'], 'Desserts': ['Sweets', 'Mithai', 'Dessert Bar'],
    'Continental': ['Bistro', 'Brasserie', 'Kitchen'], 'Thai': ['Thai Kitchen', 'Basil', 'Bangkok Bowl'],
    'Korean': ['Seoul Kitchen', 'K-Grill', 'Bibimbap Bar'], 'Street Food': ['Chaat Corner', 'Thela', 'Pav Point'],
    'Healthy Bowls': ['Salad Co', 'Greens', 'Bowl Studio'], 'Wraps & Rolls': ['Roll Point', 'Kathi Co', 'Wrap Stop'],
    'Cafe': ['Cafe', 'Coffee House', 'Brew Room'], 'Bakery': ['Bakehouse', 'Patisserie', 'Oven Fresh'],
}


def generate_restaurants():
    """Generate 500+ synthetic restaurants with realistic attributes."""
    print("Generating restaurants...")
    restaurants = []
    
    restaurant_prefixes = ['Royal', 'Golden', 'Spice', 'The', 'New', 'Fresh', 'Green', 'Red', 'Blue', 'Silver',
                           'Grand', 'Little', 'Big', 'Hot', 'Cool', 'Classic', 'Modern', 'Urban', 'Desi', 'Fusion']
    restaurant_suffixes = ['Kitchen', 'Cafe', 'Grill', 'House', 'Corner', 'Express', 'Point', 'Hub', 'Box', 'Stop',
                           'Palace', 'Dhaba', 'Bistro', 'Diner', 'Bar', 'Bowl', 'Plate', 'Table', 'Bites', 'Treats']
    
    for i in range(NUM_RESTAURANTS):
        cuisine = CUISINES[i % len(CUISINES)]
        city = CITIES[i % len(CITIES)]
        price_segment = np.random.choice(PRICE_SEGMENTS, p=[0.35, 0.45, 0.20])
        
        # Rating distribution — slightly right-skewed (most restaurants are 3.5-4.5)
        rating = np.clip(np.random.normal(3.9, 0.5), 2.0, 5.0)
        rating = round(rating, 1)
        
        # Review count correlates loosely with rating
        review_base = 50 + int(np.random.exponential(300))
        review_count = int(review_base * (0.8 + rating / 10))
        
        # Pricing
        aov_map = {'Budget': (150, 280), 'Mid-Range': (280, 500), 'Premium': (500, 900)}
        aov_range = aov_map[price_segment]
        avg_order_value = int(np.random.uniform(*aov_range))
        
        # Delivery metrics
        distance = round(np.random.uniform(0.5, 10.0), 1)
        avg_prep_time = int(np.random.uniform(10, 30))
        avg_delivery_time = int(8 + distance * 2 + np.random.uniform(-3, 5))
        
        # ETA reliability correlates with rating
        eta_base = 0.55 + rating * 0.08
        eta_reliability = min(0.98, max(0.50, eta_base + np.random.uniform(-0.08, 0.08)))
        eta_reliability = round(eta_reliability, 2)
        
        # Availability (most restaurants are available most of the time)
        availability = round(np.random.uniform(0.75, 0.98), 2)
        
        # Discount rate — budget restaurants discount more
        discount_map = {'Budget': (5, 25), 'Mid-Range': (0, 15), 'Premium': (0, 8)}
        discount_range = discount_map[price_segment]
        discount_rate = int(np.random.uniform(*discount_range))
        
        # Ad spend — premium restaurants spend more
        ad_spend = int(np.random.exponential(500) * (1 + PRICE_SEGMENTS.index(price_segment) * 0.5))
        
        name = f"{random.choice(restaurant_prefixes)} {random.choice(CUISINE_NAME_WORDS[cuisine])}"
        
        restaurants.append({
            'restaurant_id': f'R{str(i+1).zfill(4)}',
            'restaurant_name': name,
            'city': city,
            'cuisine': cuisine,
            'rating': rating,
            'review_count': review_count,
            'avg_order_value': avg_order_value,
            'distance': distance,
            'avg_prep_time': avg_prep_time,
            'avg_delivery_time': avg_delivery_time,
            'eta_reliability': eta_reliability,
            'availability': availability,
            'price_segment': price_segment,
            'discount_rate': discount_rate,
            'ad_spend': ad_spend
        })
    
    df = pd.DataFrame(restaurants)
    df.to_csv(os.path.join(OUTPUT_DIR, 'restaurants.csv'), index=False)
    print(f"  → {len(df)} restaurants generated")
    return df


def generate_users():
    """Generate 5,000+ synthetic users with behavioral attributes."""
    print("Generating users...")
    users = []
    
    base_date = datetime(2024, 1, 1)
    
    for i in range(NUM_USERS):
        segment = np.random.choice(SEGMENTS, p=SEGMENT_WEIGHTS)
        city = np.random.choice(CITIES)
        age_band = np.random.choice(AGE_BANDS, p=[0.25, 0.30, 0.22, 0.15, 0.08])
        channel = np.random.choice(CHANNELS, p=[0.25, 0.20, 0.18, 0.15, 0.15, 0.07])
        
        # Signup date — newer users more likely to be "New" segment
        if segment == 'New':
            signup_date = base_date + timedelta(days=random.randint(500, 700))
        else:
            signup_date = base_date + timedelta(days=random.randint(0, 600))
        
        # A1-A3: frequency, AOV and discount dependency come from the segment
        monthly_rate = np.random.uniform(*SEGMENT_MONTHLY_FREQ[segment])
        orders_30d = int(np.random.poisson(monthly_rate))
        orders_90d = max(orders_30d, int(np.random.poisson(monthly_rate * 3)))
        avg_order_value = int(np.random.uniform(*SEGMENT_AOV[segment]))
        discount_dependency = round(np.random.uniform(*SEGMENT_DISCOUNT_DEPENDENCY[segment]), 2)

        # Price sensitivity
        price_map = {
            'Heavy': 'Low',
            'Occasional': np.random.choice(['Low', 'Medium'], p=[0.3, 0.7]),
            'Discount-Driven': np.random.choice(['High', 'Very High'], p=[0.4, 0.6]),
            'Premium': 'Very Low',
            'Churn-Risk': np.random.choice(['Medium', 'High'], p=[0.5, 0.5]),
            'New': np.random.choice(['Medium', 'Medium-High'], p=[0.6, 0.4])
        }
        price_sensitivity = price_map[segment]
        
        preferred_cuisine = np.random.choice(CUISINES)
        
        # Days since last order
        if segment == 'Churn-Risk':
            days_since = random.randint(30, 120)
        elif segment == 'Heavy':
            days_since = random.randint(0, 3)
        elif segment == 'New':
            days_since = random.randint(5, 30)
        else:
            days_since = random.randint(2, 25)
        
        # A4: retention falls as discount dependency rises
        p_active = max(0.02, min(0.99, SEGMENT_BASE_ACTIVE[segment] - DISCOUNT_RETENTION_PENALTY * discount_dependency))
        r = random.random()
        if r < p_active:
            retention_status = 'Active'
        elif r < p_active + (1 - p_active) * 0.6:
            retention_status = 'At Risk'
        else:
            retention_status = 'Churned'

        users.append({
            'user_id': f'U{str(i+1).zfill(5)}',
            'city': city,
            'age_band': age_band,
            'signup_date': signup_date.strftime('%Y-%m-%d'),
            'acquisition_channel': channel,
            'customer_segment': segment,
            'orders_last_30d': orders_30d,
            'orders_last_90d': orders_90d,
            'avg_order_value': avg_order_value,
            'discount_dependency': discount_dependency,
            'preferred_cuisine': preferred_cuisine,
            'price_sensitivity': price_sensitivity,
            'days_since_last_order': days_since,
            'retention_status': retention_status,
            'monthly_order_rate': round(monthly_rate, 2)
        })
    
    df = pd.DataFrame(users)
    df.to_csv(os.path.join(OUTPUT_DIR, 'users.csv'), index=False)
    print(f"  → {len(df)} users generated")
    return df


def generate_orders(users_df, restaurants_df):
    """Generate orders over a 4-month window. Each user's order count follows their own
    monthly rate (A1), so segment behaviour is visible in the orders table."""
    print("Generating orders...")
    rest = restaurants_df.set_index('restaurant_id')
    rest_by_cuisine = restaurants_df.groupby('cuisine')['restaurant_id'].apply(list).to_dict()
    all_rest = restaurants_df['restaurant_id'].tolist()
    hour_probs = np.array([1, 0.5, 0.5, 0.5, 0.5, 1, 2, 3, 5, 4, 3, 5,
                           8, 9, 7, 4, 3, 4, 6.5, 9, 10, 8.5, 5.5, 3.5])
    hour_probs = hour_probs / hour_probs.sum()
    window_days = 30 * ORDER_WINDOW_MONTHS

    orders = []
    for _, user in users_df.iterrows():
        n = np.random.poisson(user['monthly_order_rate'] * ORDER_WINDOW_MONTHS)
        if user['customer_segment'] == 'New':
            # New users joined recently: only order after signup
            signup = datetime.strptime(user['signup_date'], '%Y-%m-%d')
            first_day = max(0, (signup - ORDER_WINDOW_START).days)
        else:
            first_day = 0
        if first_day >= window_days:
            continue
        n = int(round(n * (window_days - first_day) / window_days))
        for _ in range(n):
            # Restaurant choice: 60% from the user's preferred cuisine
            pool = rest_by_cuisine.get(user['preferred_cuisine'])
            rid = random.choice(pool) if pool and random.random() < 0.6 else random.choice(all_rest)
            r = rest.loc[rid]

            order_date = ORDER_WINDOW_START + timedelta(days=random.randint(first_day, window_days - 1))
            hour = int(np.random.choice(24, p=hour_probs))

            # A2: basket size blends the user's usual spend with the restaurant's price level
            order_value = max(100, int((0.6 * user['avg_order_value'] + 0.4 * r['avg_order_value'])
                                       * np.random.uniform(0.8, 1.25)))
            delivery_fee = max(0, int(15 + r['distance'] * 3 + np.random.uniform(-5, 10)))
            platform_fee = 10

            # A3: discount driven mainly by the user's dependency, partly by the restaurant
            discount_prob = user['discount_dependency'] * 0.7 + r['discount_rate'] / 100 * 0.3
            discount = int(order_value * np.random.uniform(0.05, 0.25)) if random.random() < discount_prob else 0

            restaurant_commission = round(order_value * np.random.uniform(0.17, 0.23), 2)
            delivery_cost = max(30, int(36 + r['distance'] * 4.5 + np.random.uniform(-5, 10)))
            payment_cost = round(order_value * 0.018, 2)
            refund_cost = int(order_value * 0.5) if random.random() < 0.02 else 0
            support_cost = random.choice([0, 0, 0, 0, 0, 0, 3, 5])

            # Delivery: most orders on time; unreliable restaurants run late more often
            promised = int(r['avg_prep_time'] + r['avg_delivery_time'])
            late_p = 0.04 + (1 - r['eta_reliability']) * 0.45
            if random.random() < late_p:
                actual = int(promised * np.random.uniform(1.15, 1.6))
            else:
                actual = int(promised * np.random.uniform(0.8, 1.08))
            late = 1 if actual > promised * 1.1 else 0

            cancelled = 1 if random.random() < 0.015 + (1 - r['eta_reliability']) * 0.04 else 0
            success = 1 - cancelled

            if success:
                rating = r['rating'] + np.random.normal(0, 0.4) - (np.random.uniform(0.4, 1.2) if late else 0)
                rating = round(min(5.0, max(1.0, rating)), 1)
                # A5: repeat propensity from rating, ETA reliability, discounts and segment
                p_rep = (0.28 + (rating - 3.8) * 0.12 + (r['eta_reliability'] - 0.8) * 0.3
                         - user['discount_dependency'] * 0.08 - (0.06 if late else 0)
                         + SEGMENT_REPEAT_BOOST[user['customer_segment']])
                repeat = 1 if random.random() < min(0.9, max(0.03, p_rep)) else 0
            else:
                rating, repeat = None, 0

            orders.append({
                'order_id': None, 'user_id': user['user_id'], 'restaurant_id': rid,
                'order_date': order_date.strftime('%Y-%m-%d'),
                'order_time': f"{hour:02d}:{random.randint(0, 59):02d}",
                'city': user['city'], 'cuisine': r['cuisine'], 'order_value': order_value,
                'delivery_fee': delivery_fee, 'platform_fee': platform_fee, 'discount': discount,
                'restaurant_commission': restaurant_commission, 'delivery_cost': delivery_cost,
                'payment_cost': payment_cost, 'refund_cost': refund_cost, 'support_cost': support_cost,
                'delivery_time': actual, 'promised_delivery_time': promised, 'late_delivery': late,
                'cancelled': cancelled, 'successful_order': success, 'rating': rating,
                'repeat_within_30_days': repeat,
            })

    df = pd.DataFrame(orders).sort_values(['order_date', 'order_time']).reset_index(drop=True)
    df['order_id'] = [f'O{str(i + 1).zfill(6)}' for i in range(len(df))]
    df.to_csv(os.path.join(OUTPUT_DIR, 'orders.csv'), index=False)
    print(f"  → {len(df)} orders generated")
    return df


def generate_sessions(users_df):
    """Generate 100,000 app sessions (an independent sample, not linked to orders.csv).
    Funnel depth depends on the user's intent (A6). Heavier users open the app more often."""
    print("Generating sessions...")
    weights = users_df['monthly_order_rate'].values + 0.5
    weights = weights / weights.sum()
    uids = np.random.choice(users_df['user_id'].values, size=NUM_SESSIONS, p=weights)
    intents = np.random.choice(INTENTS, size=NUM_SESSIONS, p=[0.15, 0.10, 0.15, 0.25, 0.12, 0.13, 0.10])

    sessions = []
    for i in range(NUM_SESSIONS):
        intent = intents[i]
        ts = datetime(2025, 9, 1) + timedelta(days=random.randint(0, 119),
                                               hours=random.randint(6, 23), minutes=random.randint(0, 59))
        clicks = int(np.random.poisson(INTENT_MEAN_CLICKS[intent]))
        menu_views = int(np.random.binomial(clicks, 0.75)) if clicks else 0
        cart = 1 if menu_views > 0 and random.random() < INTENT_CART_RATE[intent] else 0
        checkout = 1 if cart and random.random() < 0.76 else 0
        order = 1 if checkout and random.random() < 0.86 else 0
        duration = max(10, int(30 + clicks * 15 + menu_views * 25 + (random.randint(60, 180) if order else 0)
                               + np.random.uniform(-30, 60)))
        sessions.append({
            'session_id': f'S{str(i + 1).zfill(7)}', 'user_id': uids[i],
            'timestamp': ts.strftime('%Y-%m-%d %H:%M'), 'intent': intent,
            'restaurant_clicks': clicks, 'menu_views': menu_views, 'cart_created': cart,
            'checkout_started': checkout, 'order_completed': order, 'session_duration': duration,
        })

    df = pd.DataFrame(sessions)
    df.to_csv(os.path.join(OUTPUT_DIR, 'sessions.csv'), index=False)
    print(f"  → {len(df)} sessions generated")
    return df


def generate_experiments(users_df):
    """Simulate a 4-week, user-level 50/50 A/B test on all users.
    Treatment multiplies the user's order rate by (1 + EXPERIMENT_LIFT[segment]) (A7)."""
    print("Generating experiment data...")
    rows = []
    for _, u in users_df.iterrows():
        group = 'treatment' if random.random() < 0.5 else 'control'
        seg = u['customer_segment']
        rate = u['monthly_order_rate'] * (1 + (EXPERIMENT_LIFT[seg] if group == 'treatment' else 0))
        orders = int(np.random.poisson(rate))
        gmv = int(sum(u['avg_order_value'] * np.random.uniform(0.8, 1.25) for _ in range(orders)))
        sessions = orders + int(np.random.poisson(3 + rate * 2))
        rows.append({
            'user_id': u['user_id'], 'experiment_group': group, 'customer_segment': seg,
            'sessions': sessions, 'orders': orders, 'gmv': gmv,
            'recommendation_clicks': int(np.random.poisson(1.5 + sessions * 0.3)) if group == 'treatment' else 0,
            'converted': 1 if orders > 0 else 0,
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUTPUT_DIR, 'experiments.csv'), index=False)
    print(f"  → {len(df)} experiment records generated")
    return df


def main():
    print("=" * 60)
    print("ZOMATO PM CASE STUDY — SYNTHETIC DATA GENERATION")
    print("=" * 60)
    print()
    print("⚠ DISCLAIMER: Synthetic dataset created for portfolio analysis.")
    print("   It does NOT represent Zomato's internal data.")
    print()
    
    restaurants_df = generate_restaurants()
    users_df = generate_users()
    orders_df = generate_orders(users_df, restaurants_df)
    sessions_df = generate_sessions(users_df)
    experiments_df = generate_experiments(users_df)
    
    print()
    print("=" * 60)
    print("DATA GENERATION COMPLETE")
    print("=" * 60)
    print(f"  Users:       {len(users_df):,}")
    print(f"  Restaurants:  {len(restaurants_df):,}")
    print(f"  Orders:       {len(orders_df):,}")
    print(f"  Sessions:     {len(sessions_df):,}")
    print(f"  Experiments:  {len(experiments_df):,}")
    print(f"  Output:       {OUTPUT_DIR}")
    print()
    
    # Quick validation
    print("VALIDATION:")
    print(f"  Order values: ₹{orders_df['order_value'].min()} - ₹{orders_df['order_value'].max()} (mean: ₹{orders_df['order_value'].mean():.0f})")
    print(f"  Successful orders: {orders_df['successful_order'].mean()*100:.1f}%")
    print(f"  Late deliveries: {orders_df['late_delivery'].mean()*100:.1f}%")
    print(f"  Avg rating: {orders_df['rating'].dropna().mean():.2f}")
    print(f"  Repeat within 30d: {orders_df['repeat_within_30_days'].mean()*100:.1f}%")
    print(f"  Session-to-order: {sessions_df['order_completed'].mean()*100:.1f}%")


if __name__ == '__main__':
    main()
