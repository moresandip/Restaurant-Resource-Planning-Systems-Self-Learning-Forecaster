import csv
import random
import datetime

def generate_dataset(filename="restaurant_data.csv", days=365):
    start_date = datetime.date(2025, 1, 1)
    
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Features and Targets
        headers = [
            "date", "day_of_week", "is_weekend", "weather_condition", "is_special_event", 
            "actual_covers", "actual_servers", "actual_cooks", 
            "actual_chicken_kg", "actual_beef_kg", "actual_veggies_kg"
        ]
        writer.writerow(headers)
        
        for i in range(days):
            current_date = start_date + datetime.timedelta(days=i)
            day_of_week = current_date.weekday() # 0 = Monday, 6 = Sunday
            is_weekend = 1 if day_of_week >= 5 else 0
            
            # Weather: 0 = Clear, 1 = Rain, 2 = Snow/Extreme
            weather_condition = random.choices([0, 1, 2], weights=[0.7, 0.2, 0.1])[0]
            
            # Special Event: 5% chance
            is_special_event = 1 if random.random() < 0.05 else 0
            
            # Baseline covers based on day
            baseline_covers = 50
            if day_of_week == 4: # Friday
                baseline_covers = 110
            elif day_of_week == 5: # Saturday
                baseline_covers = 140
            elif day_of_week == 6: # Sunday
                baseline_covers = 100
                
            # Adjustments
            covers = baseline_covers
            if weather_condition == 1:
                covers = int(covers * 0.8) # 20% drop for rain
            elif weather_condition == 2:
                covers = int(covers * 0.5) # 50% drop for extreme weather
                
            if is_special_event:
                covers = int(covers * 1.5) # 50% boost for special event
                
            # Add some random noise
            covers += random.randint(-15, 15)
            covers = max(10, covers) # Ensure at least some covers
            
            # Derived Targets
            servers = max(1, int(covers / 20) + random.randint(0, 1))
            cooks = max(2, int(covers / 35) + random.randint(0, 1))
            
            chicken_kg = round(covers * 0.4 + random.uniform(-2, 5), 1)
            beef_kg = round(covers * 0.25 + random.uniform(-1, 3), 1)
            veggies_kg = round(covers * 0.6 + random.uniform(-5, 10), 1)
            
            writer.writerow([
                current_date.strftime("%Y-%m-%d"), 
                day_of_week, 
                is_weekend, 
                weather_condition, 
                is_special_event, 
                covers, 
                servers, 
                cooks, 
                max(0, chicken_kg), 
                max(0, beef_kg), 
                max(0, veggies_kg)
            ])
            
    print(f"Generated {days} days of data into {filename}")

if __name__ == "__main__":
    generate_dataset()
