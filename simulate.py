import random
import numpy as np
import matplotlib.pyplot as plt

DAYS = 365
TOTAL_CHOCOLATES = 600_000
MAX_WITHDRAW_PER_STEP = 5_000
COOLDOWN_DAYS = 7

BUCKET_WEIGHTS = [3, 1, 2, 1]
COMPARTMENTS_PER_BUCKET = [25, 3, 3, 2]

METHOD = 2  # 1 = bucket-first, 2 = global-best-fit
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

class Compartment:
    def __init__(self, balance):
        self.balance = balance
        self.last_used_day = -1000  # ensures compartments are usable at day 0

class Bucket:
    def __init__(self, weight, compartments):
        self.weight = weight
        self.compartments = compartments

    def total_balance(self):
        return sum(c.balance for c in self.compartments)

def initialize_buckets():
    total_weight = sum(BUCKET_WEIGHTS)
    buckets = []

    for weight, n_comp in zip(BUCKET_WEIGHTS, COMPARTMENTS_PER_BUCKET):
        bucket_total = TOTAL_CHOCOLATES * weight / total_weight
        mean = bucket_total / n_comp

        balances = np.random.normal(mean, mean * 0.15, n_comp) # normal dist with 15 % standard deviation
        balances = np.clip(balances, 1, None)
        balances *= bucket_total / balances.sum()

        compartments = [Compartment(b) for b in balances]
        buckets.append(Bucket(weight, compartments))
        # create buckets with each bucket having its own compartments

    return buckets

def daily_addition():
    r = random.random()
    if r < 0.5:
        return 0
    elif r < 0.75:
        return random.randint(1, 100)
    else:
        return random.randint(100, 10_000)

def daily_removal():
    r = random.random()
    if r < 0.5:
        return 0
    elif r < 0.7:
        return random.randint(1, 1_000)
    elif r < 0.9:
        return random.randint(1_000, 20_000)
    else:
        return random.randint(20_000, 40_000)

def add_chocolates(buckets, amount):
    bucket = random.choices(buckets, weights=[b.weight for b in buckets])[0]
    total = bucket.total_balance()

    for c in bucket.compartments:
        c.balance += amount * (c.balance / total)

def available_compartments(buckets, day):
    comps = []
    for b in buckets:
        for c in b.compartments:
            if day - c.last_used_day >= COOLDOWN_DAYS and c.balance > 0:
                comps.append((b, c))
    return comps

# WITHDRAW METHOD 1 (BUCKET-FIRST)
def withdraw_method_1(buckets, amount, day):
    bucket = random.choices(buckets, weights=[b.weight for b in buckets])[0]

    comps = [
        c for c in bucket.compartments
        if day - c.last_used_day >= COOLDOWN_DAYS and c.balance > 0
    ]
    comps.sort(key=lambda c: c.balance, reverse=True)

    remaining = amount
    for c in comps:
        if remaining <= 0:
            break
        take = min(c.balance, remaining)
        c.balance -= take
        c.last_used_day = day
        remaining -= take

# WITHDRAW METHOD 2 (GLOBAL)
def withdraw_method_2(buckets, amount, day):
    comps = available_compartments(buckets, day)
    comps.sort(key=lambda x: x[1].balance, reverse=True)

    remaining = amount
    for b, c in comps:
        if remaining <= 0:
            break
        take = min(c.balance, remaining)
        c.balance -= take
        c.last_used_day = day
        remaining -= take

def run_simulation():
    buckets = initialize_buckets()
    history = [[] for _ in buckets]

    for day in range(DAYS):
        add = daily_addition()
        rem = daily_removal()

        net = add - rem

        if net > 0:
            add_chocolates(buckets, net)

        elif net < 0:
            remaining = abs(net)
            while remaining > 0:
                step = min(remaining, MAX_WITHDRAW_PER_STEP)
                if METHOD == 1:
                    withdraw_method_1(buckets, step, day)
                else:
                    withdraw_method_2(buckets, step, day)
                remaining -= step

        total = sum(b.total_balance() for b in buckets)
        for i, b in enumerate(buckets):
            history[i].append(b.total_balance() / total)

    return history

def plot_results(history):
    for i, h in enumerate(history):
        plt.plot(h, label=f"Bucket {i} (weight={BUCKET_WEIGHTS[i]})")

    plt.xlabel("Day")
    plt.ylabel
    plt.ylabel("Relative Share of Chocolates")
    plt.title("Bucket Fairness Over Time")
    plt.legend()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    history = run_simulation()
    plot_results(history)
