import sqlite3
import bcrypt
import requests
import matplotlib.pyplot as plt
from datetime import datetime

# Database connection
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Create users table if not exists
cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_details (
        u_id INTEGER PRIMARY KEY AUTOINCREMENT,
        u_fname TEXT NOT NULL,
        u_lname TEXT NOT NULL,
        u_email TEXT UNIQUE NOT NULL,
        u_pwd TEXT NOT NULL
    )
""")

# Create user information table if not exists
cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_information (
        info_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        weight REAL NOT NULL,
        height REAL NOT NULL,
        bmi REAL NOT NULL,
        bmi_category TEXT NOT NULL,
        activity_level TEXT NOT NULL,
        goal TEXT NOT NULL,
        daily_calories INTEGER NOT NULL,
        protein_intake INTEGER NOT NULL,
        carb_intake INTEGER NOT NULL,
        fat_intake INTEGER NOT NULL,
        health_conditions TEXT NOT NULL,
        diet TEXT NOT NULL,
        allergies TEXT NOT NULL,
        foods_to_avoid TEXT NOT NULL,
        cuisine TEXT NOT NULL,
        meals_per_day INTEGER NOT NULL,
        cooking_time TEXT,
        water_intake TEXT,
        sugar_preference TEXT,
        spice_level TEXT,
        micronutrient_focus TEXT,
        dairy_free TEXT
    )
""")

# Create diet tables for single-day
cursor.execute("""
    CREATE TABLE IF NOT EXISTS single_day_diet (
        diet_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        date_created TEXT NOT NULL,
        breakfast TEXT,
        lunch TEXT,
        dinner TEXT,
        snacks TEXT,
        FOREIGN KEY(user_id) REFERENCES user_details(u_id)
    )
""")

# Create diet tables for weekly plans
cursor.execute("""
    CREATE TABLE IF NOT EXISTS weekly_diet (
        diet_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        date_created TEXT NOT NULL,
        monday TEXT,
        tuesday TEXT,
        wednesday TEXT,
        thursday TEXT,
        friday TEXT,
        saturday TEXT,
        sunday TEXT,
        FOREIGN KEY(user_id) REFERENCES user_details(u_id)
    )
""")

conn.commit()


# class to raise custom exception
class EmailValidationError(Exception):
    def __init__(self, message):
        super().__init__(message)


# Signup Function
def signup():
    u_fname = input("Enter your first name: ").strip().lower()
    u_lname = input("Enter your last name: ").strip().lower()

    while True:
        u_email = input("Enter your email: ").strip()
        try:
            validate_email(u_email)
            break  # If no exception, exit loop
        except EmailValidationError as e:
            print(e)  # Print the specific error message

    # Check if email already exists
    cursor.execute("SELECT * FROM user_details WHERE u_email=?", (u_email,))
    if cursor.fetchone():
        print("⚠️  Email already exists. Try logging in.")
        return

    u_password = input("Enter your password: ")

    # Insert user into the database
    hashed_pwd = hash_password(u_password)
    cursor.execute("INSERT INTO user_details (u_fname, u_lname, u_email, u_pwd) VALUES (?, ?, ?, ?)",
                   (u_fname, u_lname, u_email, hashed_pwd))
    conn.commit()
    print("✅ Signup successful! You can now log in.")
    login()


# Login function
def login():
    email = input("Enter your email: ").strip()
    password = input("Enter your password: ")
    # email = "shlok123@gmail.com"
    # password = "1234567890"

    # fetch the user from database using email
    cursor.execute("SELECT * FROM user_details WHERE u_email=?", (email,))
    user = cursor.fetchone()
    # print(user)

    # user[4] is the stored hashed password
    if user and check_password(user[4], password):
        print(f"✅ Login successful! Welcome, {user[1]} {user[2]}.")
        dashboard(user)  # Open the dashboard after login
    else:
        print("❌ Invalid email or password. Try again!")


# Function to convert password into hash password
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


# Function to check hashed password
def check_password(hashed_password, user_password):
    return bcrypt.checkpw(user_password.encode(), hashed_password.encode())


# Function to validate email and return specific error message
def validate_email(email):
    if email != email.lower():
        raise EmailValidationError("⚠️  Email must be in lowercase.")

    if not email.endswith("@gmail.com"):
        raise EmailValidationError("⚠️  Email must end with '@gmail.com'.")

    email_name = email[:-10]  # Extract part before "@gmail.com"

    if not email_name:
        raise EmailValidationError(
            "⚠️  Email must contain characters before '@gmail.com'.")

    if email_name[0].isdigit():
        raise EmailValidationError("⚠️  Email must not start with a digit.")

    if not email_name.isalnum():
        raise EmailValidationError(
            "⚠️  Email can only contain letters and digits before '@gmail.com'.")


# Function to display dashboard after login
def dashboard(user):
    while True:
        print(f"\n🌟 Welcome to Your Dashboard, {user[1]} {user[2]}! 🌟")
        print("1. Create Diet Plan")
        print("2. Manage Existing Diet")
        print("3. Track Single Day Meals")
        print("4. Nutritional Insights")
        print("5. Logout")

        choice = input("Enter your choice: ")

        if choice == "1":
            user_info = collect_user_info()
            store_user_information(user, user_info)
            create_diet_plan(user)
        elif choice == "2":
            manage_existing_diet(user)
        elif choice == "3":
            track_daily_meals(user)
        elif choice == "4":
            nutritional_insights(user)
        elif choice == "5":
            print("🔒 Logging out... Returning to the main menu.")
            break
        else:
            print("⚠️ Invalid choice! Please select a valid option.")


# Function to collect information from user
def collect_user_info():
    print("\n📋 Let's collect some details to create your personalized diet plan.\n")

    # Collect age
    while True:
        try:
            age = int(input("Enter your age: "))
            if 10 <= age <= 100:
                break
            print("⚠️ Age should be between 10 and 100.")
        except ValueError:
            print("⚠️ Please enter a valid number for age.")

    # Collect gender
    while True:
        print("Select your Gender: ")
        print("1. Male")
        print("2. Female")
        print("3. Other")

        try:
            gender_choice = int(input("Enter your gender: "))

            if gender_choice == 1:
                gender = "male"
                break
            elif gender_choice == 2:
                gender = "female"
                break
            elif gender_choice == 3:
                gender = "other"
                break
            else:
                print("Invalid choice! Please enter 1, 2, or 3.")
        except ValueError:
            print("⚠️ Please enter a valid number of gender.")

    # Collect weight
    while True:
        try:
            weight = float(input("Enter your weight (in kg): "))
            if weight > 0:
                break
            print("⚠️ Weight must be a positive number.")
        except ValueError:
            print("⚠️ Please enter a valid number for weight.")

    # Collect height
    while True:
        try:
            height = float(input("Enter your height (in cm): "))
            if height > 0:
                break
            print("⚠️ Height must be a positive number.")
        except ValueError:
            print("⚠️ Please enter a valid number for height.")

    # Calculate BMI
    height_m = height / 100     # Convert cm to meters
    bmi = weight / (height_m ** 2)

    if bmi < 18.5:
        bmi_category = "Underweight"
        suggested_goal = "muscle gain"
    elif 18.5 <= bmi < 24.9:
        bmi_category = "Normal"
        suggested_goal = "maintenance"
    elif 25 <= bmi < 29.9:
        bmi_category = "Overweight"
        suggested_goal = "weight loss"
    else:
        bmi_category = "Obese"
        suggested_goal = "weight loss"

    print(f"\n📊 Your BMI is {bmi:.2f} ({bmi_category})")
    print(f"🔹 Based on your BMI, we recommend: **{suggested_goal.upper()}**")

    # Ask user if they want to keep the suggested goal
    while True:
        keep_goal = input(
            f"Do you want to keep the suggested goal: {suggested_goal.capitalize()}? (yes/no): ").strip().lower()
        if keep_goal == "yes":
            goal = suggested_goal
            break
        elif keep_goal == "no":
            # Allow user to select a different goal
            while True:
                print("Select your Goal:")
                print("1. Weight Loss")
                print("2. Muscle Gain")
                print("3. Maintenance")

                try:
                    goal_choice = int(input("Enter your goal: "))

                    if goal_choice == 1:
                        goal = "weight loss"
                        break
                    elif goal_choice == 2:
                        goal = "muscle gain"
                        break
                    elif goal_choice == 3:
                        goal = "maintenance"
                        break
                    else:
                        print("Invalid choice! Please enter 1, 2, or 3.")
                except ValueError:
                    print("⚠️ Please enter a valid number for goal.")
            break
        else:
            print("⚠️ Invalid input. Please enter 'yes' or 'no'.")

    print(f"✅ Your selected goal: **{goal.upper()}**")

    # Collect activity level
    activity_levels = {
        "1": "Sedentary (Little to no exercise)",
        "2": "Lightly active (Exercise 1-3 days/week)",
        "3": "Moderately active (Exercise 3-5 days/week)",
        "4": "Very active (Hard exercise 6-7 days/week)",
        "5": "Super active (Very intense daily exercise or physical job)"
    }
    while True:
        print("\nSelect your activity level:")
        for key, value in activity_levels.items():
            print(f"{key}. {value}")

        try:
            activity_choice = int(input("Enter your choice (1-5): "))

            if 1 <= activity_choice <= 5:
                activity_level = activity_levels[str(activity_choice)]  # Convert int to string
                break
            else:
                print("⚠️ Invalid choice. Please select a number between 1 and 5.")
        except ValueError:
            print("⚠️ Please enter a valid number for activity level.")

    print(f"✅ Your selected activity level: **{activity_level.upper()}**")

    # Calculate daily calorie needs
    daily_calories = calculate_calories(weight, height, age, gender, activity_level, goal)
    print(f"\n🔥 Recommended Daily Calories needs: {daily_calories} kcal")

    # Ask the user if they want to keep the suggested calories
    while True:
        keep_calories = input("Do you want to keep the suggested daily calories? (yes/no): ").strip().lower()
        if keep_calories == "yes":
            break  # Keep suggested calories
        elif keep_calories == "no":
            while True:
                try:
                    daily_calories = int(input("Enter your preferred daily calorie intake: "))
                    if daily_calories > 0:
                        break
                    print("⚠️ Please enter a positive number for daily calories.")
                except ValueError:
                    print("⚠️ Please enter a valid number.")
            break
        else:
            print("⚠️ Invalid input. Please enter 'yes' or 'no'.")

    print(f"\n✅ Your final daily calorie intake: {daily_calories} kcal")

    # Calculate macronutrients
    suggested_protein, suggested_carbs, suggested_fat = calculate_macros(daily_calories, goal)

    print("\n💪 **Macronutrient Breakdown (Suggested)**:")
    print(f"🥩 Protein: {suggested_protein}g")
    print(f"🍞 Carbohydrates: {suggested_carbs}g")
    print(f"🛢️ Fat: {suggested_fat}g")

    # Ask user if they want to keep suggested macros
    while True:
        keep_macros = input("\nDo you want to keep the suggested macronutrient values? (yes/no): ").strip().lower()

        if keep_macros == "yes":
            protein_intake = suggested_protein
            carb_intake = suggested_carbs
            fat_intake = suggested_fat
            break
        elif keep_macros == "no":
            protein_intake = int(input("Enter your preferred protein intake (g): "))
            carb_intake = int(input("Enter your preferred carb intake (g): "))
            fat_intake = int(input("Enter your preferred fat intake (g): "))
            break
        else:
            print("⚠️ Invalid input. Please enter 'yes' or 'no'.")

    print(f"\n✅ Your final macronutrient targets: {protein_intake}g Protein, {carb_intake}g Carbs, {fat_intake}g Fat")

    # Collect health conditions
    while True:
        try:
            print("\nEnter your health conditions (if any) or select 'None':")
            print("1. Diabetes")
            print("2. Heart Issues")
            print("3. High Blood Pressure")
            print("4. Thyroid")
            print("5. High Cholesterol")
            print("6. None")

            health_choice = int(input("Enter your choice: "))

            if health_choice == 1:
                health_conditions = "diabetes"
                break
            elif health_choice == 2:
                health_conditions = "heart issues"
                break
            elif health_choice == 3:
                health_conditions = "high blood pressure"
                break
            elif health_choice == 4:
                health_conditions = "thyroid"
                break
            elif health_choice == 5:
                health_conditions = "high cholesterol"
                break
            elif health_choice == 6:
                health_conditions = "none"
                break
            else:
                print("⚠️ Invalid choice! Please enter a number between 1 and 6.")
        except ValueError:
            print("⚠️ Please enter a valid number for health condition.")

    # Collect diet types
    diet_types = ["vegetarian", "vegan", "keto", "paleo", "pescetarian", "gluten free", "grain free", "whole 30", "low sodium", "fodmap", "primal"]   # Available diet types

    while True:
        print("\n🌱 Available Diet Types:")
        for diet in diet_types:
            print(f" - {diet.capitalize()}")  

        diet_input = input("\nEnter your diet types (comma-separated, e.g., Vegan, Keto, Gluten Free) or type 'none': ").strip().lower()
        
        if diet_input == "none":
            selected_diets = []  
            break

        selected_diets = [] 

        # add diets to the list
        for diet in diet_input.split(","):
            selected_diets.append(diet.strip())

        # Check if all entered diets are valid
        if all(diet in diet_types for diet in selected_diets):
            break

        print(f"⚠️ Invalid choice! Please select from the available diet types.")

    print(f"\n✅ Your selected diet types: {', '.join(selected_diets) if selected_diets else 'No dietary restrictions'}")

    # Allergies & ingredients to Avoid
    allergy_options = ["dairy", "egg", "gluten", "grain", "peanut", "seafood", "sesame", "shellfish", 
    "soy", "sulfite", "tree nut", "wheat"]

    while True:
        print("\n🚨 Allergies Types:")
        for allergy in allergy_options:
            print(f" - {allergy.capitalize()}")  

        allergy_input = input("\nEnter your allergies (comma-separated, e.g., Dairy, Peanut) or type 'none': ").strip().lower()
        
        if allergy_input == "none":
            selected_allergies = []
            break
        
        selected_allergies = []

        # add allergies to the list
        for allergies in allergy_input.split(","):
            selected_allergies.append(allergies.strip())

        # Check if all entered allergies are valid
        if all(allergy in allergy_options for allergy in selected_allergies):
            break

        print(f"⚠️ Invalid choice! Please select from the available allergy options.")

    print(f"\n✅ Your recorded allergies: {', '.join(selected_allergies) if selected_allergies else 'No allergies reported'}")

    # Collect food to avoid
    exclude_ingredients = ["onion", "garlic", "mushroom", "tomato", "cheese", "coconut", "chili", 
                       "cilantro", "cucumber", "eggplant", "olives", "paprika"]

    while True:
        print("\n🚫 Ingredients Type to Exclude:")
        for ingredient in exclude_ingredients:
            print(f" - {ingredient.capitalize()}")  

        avoid_input = input("\nEnter ingredients you want to exclude (comma-separated, e.g., Onion, Garlic) or type 'none': ").strip().lower()
        
        if avoid_input == "none":
            selected_ingredients = []
            break

        selected_ingredients = []

        # add ingredient to the list
        for ingredient in avoid_input.split(","):
            selected_ingredients.append(ingredient.strip())

        # Check if all entered ingredients are valid
        if all(ingredient in exclude_ingredients for ingredient in selected_ingredients):
            break

        print(f"⚠️ Invalid choice! Please select from the available ingredients.")

    print(f"\n✅ Ingredients you want to exclude: {', '.join(selected_ingredients) if selected_ingredients else 'No exclusions'}")


    # Collect Preferred cuisine
    cuisine_options = ["african", "american", "british", "cajun", "caribbean", "chinese", "eastern european", 
    "european", "french", "german", "greek", "indian", "irish", "italian", "japanese", "jewish", "korean", 
    "latin american", "mediterranean", "mexican", "middle eastern", "nordic", "southern", "spanish", "thai", "vietnamese"]

    while True:
        print("\n🌍 Cuisines Lists :")
        for cuisine in cuisine_options:
            print(f" - {cuisine.capitalize()}")  

        cuisine_input = input("\nEnter your preferred cuisines (comma-separated, e.g., Italian, Mexican) or type 'none': ").strip().lower()
        
        if cuisine_input == "none":
            selected_cuisines = []  
            break

        selected_cuisines = []

        # add cuisine to the list
        for cuisine in cuisine_input.split(","):
            selected_cuisines.append(cuisine.strip())

        # Check if all entered cuisine are valid
        if all(cuisine in cuisine_options for cuisine in selected_cuisines):
            break

        print(f"⚠️ Invalid choice! Please select from the available cuisines.")

    print(f"\n✅ Your selected cuisines: {', '.join(selected_cuisines) if selected_cuisines else 'No preference'}")

    # Collect Meal frequency (Only 2, 3, or 4 meals per day)
    while True:
        try:
            meals_per_day = int(input("How many meals per day? (2, 3, or 4): "))
            if meals_per_day in [2, 3, 4]:
                break
            print("⚠️ Invalid choice! You can only choose 2, 3, or 4 meals per day.")
        except ValueError:
            print("⚠️ Please enter a valid number (2, 3, or 4).")

    # Ask if user wants to add additional details
    additional_info = input("\n🤔 Can you add additional information to get a stronger diet recommendation? (yes/no): ").strip().lower()

    # Collect additional optional details
    if additional_info == "yes":

        # Cooking time preference
        while True:
            cooking_time = input("\nEnter preferred cooking time (Quick <20 mins, Medium 30-45 mins, No Limit) or press Enter to skip: ").strip().lower()
            if cooking_time in ["quick", "medium", "no limit"]:
                break
            elif cooking_time == "":
                cooking_time = "none"
                print("skipped...")
                break
            else:
                print("⚠️ Invalid choice! Please enter 'Quick', 'Medium', or 'No Limit'.")

        # Daily water intake
        while True:
            try:
                water_intake = input("\nEnter your daily water intake in liters (e.g., 2.5) or press Enter to skip: ").strip()
                if water_intake == "":
                    water_intake = "none"
                    print("skippped...")
                    break
                water_intake = float(water_intake)
                if water_intake > 0:
                    break
                print("⚠️ Please enter a valid positive number.")
            except ValueError:
                print("⚠️ Please enter a number (e.g., 2.5).")

        # Sugar Intake Preference
        while True:
            try:
                sugar_preference = input("\nDo you prefer low-sugar meals? (yes/no) or press Enter to skip: ").strip().lower()
                if sugar_preference in ["yes", "no"]:
                    break
                elif sugar_preference == "":
                    sugar_preference = "none"
                    print("skipped...")
                    break
                else: 
                    print("⚠️ Invalid choice! Please enter 'yes' or 'no'.")
            except Exception as e:
                print(f"⚠️ Error: {e}")

        # Spicy Food Tolerance
        while True:
            spice_level = input("\nHow spicy do you like your food? (Mild, Medium, Spicy) or press Enter to skip: ").strip().lower()
            if spice_level in ["mild", "medium", "spicy"]:
                break
            elif spice_level == "":
                spice_level = "none"
                print("skipped...")
                break
            else:
                print("⚠️ Invalid choice! Please enter 'Mild', 'Medium', or 'Spicy'.")

        # Micronutrient Preference 

        # WHO Recommended Daily Intake for Basic Micronutrients (in mg or µg)
        micronutrient_values = {
            "iron": 18,          # mg
            "calcium": 1000,     # mg
            "vitamin c": 90,     # mg
            "vitamin d": 15,     # µg
            "zinc": 11,          # mg
            "magnesium": 400     # mg
        }

        # Show the suggested micronutrients with WHO values
        print("\n🔬 Based on WHO recommendations, these are the daily intake values for key micronutrients:")
        for micronutrient, value in micronutrient_values.items():
            unit = "mg" if micronutrient != "vitamin d" else "µg"
            print(f" - {micronutrient.capitalize()}: {value}{unit}")

        selected_micronutrient_values = {}  

        # Ask if the user wants to keep the suggested values
        while True:
            try:
                keep_micronutrient_values = input("\nDo you want to keep these recommended micronutrient values? (yes/no): ").strip().lower()
                if keep_micronutrient_values == "yes":
                    micronutrient_focus = micronutrient_values.copy()
                    break
                elif keep_micronutrient_values == "no":
                    break
                else:
                    print("⚠️ Invalid input. Please enter 'yes' or 'no'.")
            except Exception as e:
                print(f"⚠️ Error: {e}")

        # If the user wants to modify micronutrient values
        if keep_micronutrient_values == "no":
            print("\n🔄 You can now enter your preferred micronutrient values (or press Enter to skip any).")

            for micronutrient, value in micronutrient_values.items():
                unit = "mg" if micronutrient != "vitamin d" else "µg"
                while True:
                    try:
                        user_value = input(f"Enter your daily intake for {micronutrient.capitalize()} (default {value}{unit}): ").strip()
                        
                        if user_value == "":  
                            selected_micronutrient_values[micronutrient] = value
                            print("skipped...")
                            break
                        
                        user_value = float(user_value)
                        
                        if user_value > 0:  
                            selected_micronutrient_values[micronutrient] = user_value
                            break
                        
                        print("⚠️ Please enter a positive number.")
                    except ValueError:
                        print("⚠️ Please enter a valid numeric value.")

            # Assign modified values to micronutrient_focus
            micronutrient_focus = selected_micronutrient_values.copy()

        # Display the final selected micronutrient values
        print("\n✅ Your final micronutrient intake targets:")
        for micronutrient, value in micronutrient_focus.items():
            unit = "mg" if micronutrient != "vitamin d" else "µg"
            print(f" - {micronutrient.capitalize()}: {value}{unit}")

        
        # Dairy-Free Option
        while True:
            dairy_free = input("\nDo you want to exclude dairy from your diet? (yes/no) or press Enter to skip: ").strip().lower()
            if dairy_free in ["yes", "no"]:
                break
            elif dairy_free == "":
                dairy_free = "none"
                print("skipped")
                break
            else:
                print("⚠️ Invalid choice! Please enter 'yes' or 'no'.")

        print("\n✅ Additional Information Collected Successfully!")

        # Store collected information
        additional_details = {
            "cooking_time": cooking_time,
            "water_intake": water_intake,
            "sugar_preference": sugar_preference,
            "spice_level": spice_level,
            "micronutrient_focus": micronutrient_focus,
            "dairy_free": dairy_free
        }

        print("\n📋 Summary of Additional Information:")
        for key, value in additional_details.items():
            print(f" - {key.replace('_', ' ').capitalize()}: {value.capitalize() if isinstance(value, str) else value}")

    else:
        cooking_time, water_intake, sugar_preference, spice_level, micronutrient_focus, dairy_free = ["none"] * 6
    

    # Store collected information
    user_info = {
        "age": age, "gender": gender, "weight": weight, "height": height, "bmi": bmi, "bmi_category": bmi_category,
        "activity_level": activity_level, "goal": goal, "daily_calories": daily_calories, "protein_intake": protein_intake, 
        "carb_intake": carb_intake, "fat_intake": fat_intake ,"health_conditions": health_conditions,
        "diet": selected_diets, "allergies": selected_allergies, "foods_to_avoid": selected_ingredients, "cuisine": selected_cuisines,
        "meals_per_day": meals_per_day, "cooking_time": cooking_time, "water_intake": water_intake,
        "sugar_preference": sugar_preference, "spice_level": spice_level, "micronutrient_focus": micronutrient_focus,
        "dairy_free": dairy_free
    }

    print("\n✅ Information collected successfully! Proceeding with diet plan creation...")
    return user_info


# Function to calculate daily calories need
def calculate_calories(weight, height, age, gender, activity_level, goal):
    
    # Calculate BMR
    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:  # Female & Other
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

    # Activity level multipliers
    activity_multipliers = {
        "Sedentary (Little to no exercise)": 1.2,
        "Lightly active (Exercise 1-3 days/week)": 1.375,
        "Moderately active (Exercise 3-5 days/week)": 1.55,
        "Very active (Hard exercise 6-7 days/week)": 1.725,
        "Super active (Very intense daily exercise or physical job)": 1.9
    }
    
    # Calculate TDEE
    tdee = bmr * activity_multipliers[activity_level]

    # Adjust calories based on goal
    if goal == "weight loss":
        final_calories = tdee - 500
    elif goal == "muscle gain":
        final_calories = tdee + 300
    else:  # Maintenance
        final_calories = tdee

    return round(final_calories)  # Return rounded calorie count


# Function to calculate protein, carb, and fat intake
def calculate_macros(daily_calories, goal):

    # Macronutrient distribution based on goal
    macros_distribution = {
        "weight loss": {"carbs": 0.40, "protein": 0.35, "fat": 0.25},
        "muscle gain": {"carbs": 0.50, "protein": 0.30, "fat": 0.20},
        "maintenance": {"carbs": 0.50, "protein": 0.25, "fat": 0.25}
    }

    # Get the correct macro split
    macro_split = macros_distribution[goal]

    # Convert calorie percentage into grams
    protein_grams = (daily_calories * macro_split["protein"]) / 4
    carb_grams = (daily_calories * macro_split["carbs"]) / 4
    fat_grams = (daily_calories * macro_split["fat"]) / 9

    return round(protein_grams), round(carb_grams), round(fat_grams)


# Function to store user information in the database
def store_user_information(user, user_info):
    cursor.execute("""
        INSERT INTO user_information (
            first_name, last_name, age, gender, weight, height, bmi, bmi_category, 
            activity_level, goal, daily_calories, protein_intake, carb_intake, fat_intake, 
            health_conditions, diet, allergies, foods_to_avoid, cuisine, meals_per_day, 
            cooking_time, water_intake, sugar_preference, spice_level, micronutrient_focus, dairy_free
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user[1], user[2], user_info["age"], user_info["gender"], user_info["weight"], user_info["height"],
        user_info["bmi"], user_info["bmi_category"], user_info["activity_level"], user_info["goal"], 
        user_info["daily_calories"], user_info["protein_intake"], user_info["carb_intake"], user_info["fat_intake"], 
        user_info["health_conditions"], ', '.join(user_info["diet"]), ', '.join(user_info["allergies"]),
        ', '.join(user_info["foods_to_avoid"]), ', '.join(user_info["cuisine"]), user_info["meals_per_day"], 
        user_info["cooking_time"], user_info["water_intake"], user_info["sugar_preference"], user_info["spice_level"], 
        str(user_info["micronutrient_focus"]), user_info["dairy_free"]
    ))
    conn.commit()
    print("\n✅ User information stored successfully!")

import requests
from dotenv import load_dotenv
import os

# Spoonacular API Key
load_dotenv()
API_KEY = os.getenv("SPOONACULAR_API_KEY")


def create_diet_plan(user):
    
    # Retrieve the latest user information from the database
    cursor.execute("SELECT * FROM user_information WHERE first_name=? AND last_name=? ORDER BY info_id DESC LIMIT 1",
                   (user[1], user[2]))
    user_info = cursor.fetchone()

    if not user_info:
        print("⚠️ No user information found! Please create a diet plan first.")
        return

    print("\n🥗 Generating your diet plan based on your profile...\n")

    # Extract relevant information
    (info_id, first_name, last_name, age, gender, weight, height, bmi, bmi_category, activity_level, goal, daily_calories,
     protein_intake, carb_intake, fat_intake, health_conditions, diet, allergies, foods_to_avoid, cuisine, meals_per_day,
     cooking_time, water_intake, sugar_preference, spice_level, micronutrient_focus, dairy_free) = user_info

    # Ask user if they want a single-day or weekly diet plan
    while True:
        plan_type = input("\nDo you want to create a diet plan for a single day or weekly? (Press 1 for single day, 2 for weekly): ").strip()
        if plan_type in ["1", "2"]:
            break
        print("⚠️ Invalid choice! Please enter 1 for single day or 2 for weekly.")

    # Process Health Conditions
    exclude_ingredients = []
    
    if "diabetes" in health_conditions:
        exclude_ingredients.append("sugar, high glycemic foods")
    if "heart issue" in health_conditions:
        exclude_ingredients.append("saturated fats, trans fats, fried food")
    if "high blood pressure" in health_conditions:
        exclude_ingredients.append("salt, sodium, processed foods")
    if "thyroid" in health_conditions:
        exclude_ingredients.append("soy, cruciferous vegetables")
    if "high cholesterol" in health_conditions:
        exclude_ingredients.append("fried foods, trans fats, high cholesterol foods")
    
    # Process Spice Level
    if spice_level == "medium":
        exclude_ingredients.append("chili, cayenne, hot sauce, jalapeno")
    elif spice_level == "spicy":
        exclude_ingredients.append("extra hot sauce, habanero")
    
    # Combine exclusions into a single string
    exclude_str = ",".join(exclude_ingredients + [allergies, foods_to_avoid])

    # Prepare parameters for Spoonacular API
    params = {
        "apiKey": API_KEY,
        "timeFrame": "day" if plan_type == "1" else "week",
        "targetCalories": daily_calories,
        "diet": diet if diet != "none" else "",
        "exclude": exclude_str,
        "cuisine": cuisine if cuisine != "none" else "",
        "maxReadyTime": 30 if cooking_time == "quick" else 45 if cooking_time == "medium" else "",
        "minProtein": protein_intake if protein_intake else "",
        "minCarbs": carb_intake if carb_intake else "",
        "maxFat": fat_intake if fat_intake else "",
    }

    # Add sugar preference filter
    if sugar_preference == "yes":
        params["maxSugar"] = 10  # Maximum 10g of sugar per serving

    # dairy free option
    if dairy_free == "yes":
        params["exclude"] += ",dairy"

    # Make API request
    response = requests.get("https://api.spoonacular.com/mealplanner/generate", params=params)
    data = response.json()

    # print("API Response Status Code:", response.status_code)  # Debugging
    # print("API Response Data:", data)  # Debugging

    if plan_type == "1":
        if "meals" not in data:
            print("⚠️ Unable to generate a diet plan. Please try again later.")
            return
        meals = data["meals"]
    else:
        if "week" not in data:
            print("⚠️ Unable to generate a weekly diet plan. Please try again later.")
            return
        weekly_plan = data["week"]

    # Ensure Correct Meal Frequency
    meal_types = ["Breakfast", "Lunch", "Dinner"] if meals_per_day == 3 else ["Breakfast", "Dinner"]
    if meals_per_day == 4:
        meal_types = ["Breakfast", "Lunch", "Snacks", "Dinner"]

    # Micronutrient Filtering
    if micronutrient_focus != "none":
        print("\n🔬 Filtering meals based on your micronutrient needs...")
        required_micronutrients = ["iron", "calcium", "vitamin c", "vitamin d", "zinc", "magnesium"]
        
        def filter_micronutrients(meal_list):
            # Filter meals that contain the required micronutrients.
            filtered_meals = []
            for meal in meal_list:
                meal_id = meal["id"]
                nutrition_url = f"https://api.spoonacular.com/recipes/{meal_id}/nutritionWidget.json?apiKey={API_KEY}"
                nutrition_response = requests.get(nutrition_url)
                nutrition_data = nutrition_response.json()

                if "nutrients" in nutrition_data:
                    nutrients = {nutrient["name"].lower(): nutrient["amount"] for nutrient in nutrition_data["nutrients"]}
                    if any(nutrient in nutrients for nutrient in required_micronutrients):
                        filtered_meals.append(meal)

            return filtered_meals if filtered_meals else meal_list  # Fallback to original meals if no match

        if plan_type == "1":
            meals = filter_micronutrients(meals)
        else:
            for day in weekly_plan:
                weekly_plan[day]["meals"] = filter_micronutrients(weekly_plan[day]["meals"])

    def get_unique_meals(meals):
        # Ensures the correct number of unique meals per day.
        unique_meals = []
        used_titles = set()

        for meal in meals:
            if meal["title"] not in used_titles:
                unique_meals.append(meal)
                used_titles.add(meal["title"])
                if len(unique_meals) == meals_per_day:
                    break

        # If not enough unique meals exist, request an extra meal
        while len(unique_meals) < meals_per_day:
            extra_meal_response = requests.get("https://api.spoonacular.com/recipes/random", params={"apiKey": API_KEY, "number": 1})
            extra_meal_data = extra_meal_response.json()

            if "recipes" in extra_meal_data and len(extra_meal_data["recipes"]) > 0:
                new_meal = extra_meal_data["recipes"][0]
                if new_meal["title"] not in used_titles:
                    unique_meals.append({"title": new_meal["title"], "readyInMinutes": new_meal["readyInMinutes"], "sourceUrl": new_meal["sourceUrl"]})
                    used_titles.add(new_meal["title"])

        return unique_meals

    if plan_type == "1":
        meals = get_unique_meals(meals)
    else:
        for day in weekly_plan:
            weekly_plan[day]["meals"] = get_unique_meals(weekly_plan[day]["meals"])

    # ✅ **Display the Diet Plan**
    if plan_type == "1":
        print("\n🍽️ **Your Personalized Diet Plan for a Single Day:**\n")
        diet_plan = {}  

        for i in range(meals_per_day):
            print(f"🍛 {meal_types[i]}: {meals[i]['title']} - {meals[i]['readyInMinutes']} mins - {meals[i]['sourceUrl']}")
            diet_plan[meal_types[i]] = meals[i]['title']  # Store meal names

        # Store the single-day diet plan
        cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
        user_id = cursor.fetchone()[0]
        store_diet_plan(user_id, "single", diet_plan)

    else:
        print("\n🍽️ **Your Personalized Diet Plan for the Week:**\n")
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekly_diet_plan = {}
        
        for day in days:
            if day.lower() in weekly_plan:
                print(f"\n📅 {day}:")
                daily_meals = weekly_plan[day.lower()]["meals"]
                weekly_diet_plan[day] = ", ".join([meal['title'] for meal in daily_meals])
                
                for i in range(meals_per_day):
                    print(f"🍛 {meal_types[i]}: {daily_meals[i]['title']} - {daily_meals[i]['readyInMinutes']} mins - {daily_meals[i]['sourceUrl']}")

        # Store the weekly diet plan
        cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
        user_id = cursor.fetchone()[0]
        store_diet_plan(user_id, "weekly", weekly_diet_plan)

    print("\n✅ Enjoy your personalized meals!")
    return diet_plan if plan_type == "1" else weekly_diet_plan


# Function to store diet plans
def store_diet_plan(user_id, plan_type, diet_plan):
    date_created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if plan_type == "single":
        cursor.execute("""
            INSERT INTO single_day_diet (user_id, date_created, breakfast, lunch, dinner, snacks)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, date_created, diet_plan.get("Breakfast"), diet_plan.get("Lunch"), diet_plan.get("Dinner"), diet_plan.get("Snacks")))
    else:
        cursor.execute("""
            INSERT INTO weekly_diet (user_id, date_created, monday, tuesday, wednesday, thursday, friday, saturday, sunday)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, date_created, *diet_plan.values()))
    conn.commit()


# Placeholder function for "Manage Existing Diet"
def manage_existing_diet(user):
    while True:
        print("\n📋 Manage Your Diet Plans:")
        print("1. View My Diet Plans")
        print("2. Delete a Diet Plan")
        print("3. Recalculate My Diet Plan")
        print("4. Export your latest Information and My Diet Plan in txt file")
        print("5. Go Back to Dashboard")
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                view_diet_plans(user)
            elif choice == 2:
                delete_diet_plan(user)
            elif choice == 3:
                recalculate_diet_plan(user)
            elif choice == 4:
                export_diet_plan(user)
            elif choice == 5:
                print("Returning to Dashboard...")
                break
            else:
                print("⚠️ Invalid choice! Please select a valid option.")
        except ValueError:
            print("⚠️ Invalid input! Please enter a number between 1 and 5.")


# Function to view diets
def view_diet_plans(user):
    cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
    user_id = cursor.fetchone()[0]

    cursor.execute("SELECT diet_id, date_created FROM single_day_diet WHERE user_id=?", (user_id,))
    single_day_plans = cursor.fetchall()

    cursor.execute("SELECT diet_id, date_created FROM weekly_diet WHERE user_id=?", (user_id,))
    weekly_plans = cursor.fetchall()

    if not single_day_plans and not weekly_plans:
        print("⚠️ No saved diet plans found.")
        return

    print("\n📋 Your Saved Diet Plans:")
    all_plans = single_day_plans + weekly_plans
    plan_labels = ["Single-Day Plan"] * len(single_day_plans) + ["Weekly Plan"] * len(weekly_plans)

    for i, (diet_id, date_created) in enumerate(all_plans, start=1):
        print(f"{i}. {plan_labels[i - 1]} ({date_created})")

    try:
        choice = int(input("Enter the number of the plan you want to view: "))

        if 1 <= choice <= len(single_day_plans):
            # Fetch and display single-day diet
            diet_id = single_day_plans[choice - 1][0]
            cursor.execute("SELECT * FROM single_day_diet WHERE diet_id=?", (diet_id,))
            diet = cursor.fetchone()

            print("\n🍽️ Your Single-Day Diet Plan:")
            meal_types = ["Breakfast", "Lunch", "Dinner", "Snacks"]
            meal_emojis = ["🍛", "🍱", "🍽️", "🍪"]

            for i, meal in enumerate(diet[3:]):
                if meal:
                    print(f"{meal_emojis[i]} {meal_types[i]}: {meal}")

        elif len(single_day_plans) < choice <= len(single_day_plans) + len(weekly_plans):
            diet_id = weekly_plans[choice - len(single_day_plans) - 1][0]
            cursor.execute("SELECT * FROM weekly_diet WHERE diet_id=?", (diet_id,))
            diet = cursor.fetchone()
            print("\n🍽️ Your Weekly Diet Plan: \n")
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            for i, day in enumerate(days, start=3):
                print(f"📅 {day}: {diet[i]}")

        else:
            print("⚠️ Invalid choice. Please select a valid option.")
    
    except (ValueError, IndexError):
        print("⚠️ Invalid input! Please enter a valid number.")



# Function to delete diet plan
def delete_diet_plan(user):
    cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
    user_id = cursor.fetchone()[0]
    
    # Fetch all diet plans
    cursor.execute("SELECT diet_id, date_created FROM single_day_diet WHERE user_id=?", (user_id,))
    single_plans = cursor.fetchall()
    
    cursor.execute("SELECT diet_id, date_created FROM weekly_diet WHERE user_id=?", (user_id,))
    weekly_plans = cursor.fetchall()
    
    if not single_plans and not weekly_plans:
        print("⚠️ No diet plans found to delete.")
        return
    
    # Combine plans with their types
    all_plans = []
    for plan in single_plans:
        all_plans.append(('single', plan[0], plan[1]))
    for plan in weekly_plans:
        all_plans.append(('weekly', plan[0], plan[1]))
    
    # Display plans
    print("\n🗑️ Select a Diet Plan to Delete:")
    for idx, (plan_type, diet_id, date) in enumerate(all_plans, 1):
        print(f"{idx}. {plan_type.capitalize()}-Day Plan ({date})")
    
    try:
        while True:
            choice = int(input("\nEnter the number of the plan to delete: "))
            if choice < 1 or choice > len(all_plans):
                print("⚠️ Invalid choice!")
                continue
            else:
                break
        
        # Get selected plan details
        plan_type, diet_id, date = all_plans[choice-1]
        
        # Confirmation
        while True:
            confirm = input(f"\nAre you sure you want to delete the {plan_type}-day plan from {date}? (yes/no): ").lower()
            if confirm not in ['yes', 'no']:
                print("⚠️  Invalid choice! Please enter yes or no ")
                continue
            elif confirm == 'yes':
                # Delete from database
                if plan_type == 'single':
                    cursor.execute("DELETE FROM single_day_diet WHERE diet_id=?", (diet_id,))
                else:
                    cursor.execute("DELETE FROM weekly_diet WHERE diet_id=?", (diet_id,))
                    
                conn.commit()
                print("✅ Diet plan deleted successfully!")
                return
            else:
                print("🚫 Deletion cancelled.")
                return
        
    except ValueError:
        print("⚠️ Invalid input! Please enter a valid number.")


# Function to recalculate the diet plan
def recalculate_diet_plan(user):
    # Recalculate and update an existing diet plan based on new user inputs.

    cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
    user_id = cursor.fetchone()[0]

    # Fetch all diet plans of the user
    cursor.execute("SELECT diet_id, date_created FROM single_day_diet WHERE user_id=?", (user_id,))
    single_day_plans = cursor.fetchall()

    cursor.execute("SELECT diet_id, date_created FROM weekly_diet WHERE user_id=?", (user_id,))
    weekly_plans = cursor.fetchall()

    if not single_day_plans and not weekly_plans:
        print("⚠️ No saved diet plans found.")
        return

    # Display available diet plans
    print("\n📋 Your Saved Diet Plans:")
    diet_options = []
    for i, (diet_id, date_created) in enumerate(single_day_plans, start=1):
        print(f"{i}. Single-Day Plan ({date_created})")
        diet_options.append(("single", diet_id))

    for j, (diet_id, date_created) in enumerate(weekly_plans, start=len(single_day_plans) + 1):
        print(f"{j}. Weekly Plan ({date_created})")
        diet_options.append(("weekly", diet_id))

    # Ask user which plan to recalculate
    try:
        choice = int(input("Enter the number of the diet plan you want to recalculate: "))
        if choice < 1 or choice > len(diet_options):
            print("⚠️ Invalid choice! Please select a valid option.")
            return
    except ValueError:
        print("⚠️ Please enter a valid number!")
        return

    diet_type, diet_id = diet_options[choice - 1]

    # Fetch latest user information
    cursor.execute("SELECT * FROM user_information WHERE first_name=? AND last_name=? ORDER BY info_id DESC LIMIT 1",
                   (user[1], user[2]))
    user_info_row = cursor.fetchone()

    if not user_info_row:
        print("⚠️ No existing user information found!")
        return

    # Convert user information to dictionary
    user_info = {
        "age": user_info_row[3],
        "gender": user_info_row[4],
        "weight": user_info_row[5],
        "height": user_info_row[6],
        "activity_level": user_info_row[9],
        "goal": user_info_row[10],
        "daily_calories": user_info_row[11],
        "diet": user_info_row[15],
        "allergies": user_info_row[16],
        "foods_to_avoid": user_info_row[17],
        "cuisine": user_info_row[18],
        "cooking_time": user_info_row[20],
        "protein_intake": user_info_row[21],
        "carb_intake": user_info_row[22],
        "fat_intake": user_info_row[23],
        "micronutrient_focus": user_info_row[24]
    }

    print("\n🔄 Recalculate Diet Plan")
    print("Update your information (press Enter to keep current values):")

    # Allow user to update selective fields
    for field in ["age", "weight", "height"]:
        while True:
            try:
                new_value = input(f"\nCurrent {field}: {user_info[field]}\nNew {field} (or press Enter to keep current): ").strip()
                if new_value:
                    new_value = float(new_value) if field != "age" else int(new_value)
                    if new_value <= 0:
                        print(f"⚠️ {field.capitalize()} must be positive!")
                        continue
                    user_info[field] = new_value
                break
            except ValueError:
                print(f"⚠️ Please enter a valid number for {field}!")

    # Activity Level Update
    activity_levels = {
        "1": "Sedentary (Little to no exercise)",
        "2": "Lightly active (Exercise 1-3 days/week)",
        "3": "Moderately active (Exercise 3-5 days/week)",
        "4": "Very active (Hard exercise 6-7 days/week)",
        "5": "Super active (Very intense daily exercise or physical job)"
    }
    print("\nSelect new activity level:")
    for key, value in activity_levels.items():
        print(f"{key}. {value}")

    choice = input("Enter choice (1-5) or press Enter to keep current: ").strip()
    if choice in activity_levels:
        user_info['activity_level'] = activity_levels[choice]

    # Goal Update
    goals = {
        "1": "weight loss",
        "2": "muscle gain",
        "3": "maintenance"
    }
    print("\nSelect new goal:")
    print("1. Weight Loss\n2. Muscle Gain\n3. Maintenance")

    choice = input("Enter choice (1-3) or press Enter to keep current: ").strip()
    if choice in goals:
        user_info['goal'] = goals[choice]

    # Recalculate daily calories
    user_info['daily_calories'] = calculate_calories(
        user_info['weight'], user_info['height'], user_info['age'], user_info['gender'],
        user_info['activity_level'], user_info['goal']
    )

    # Recalculate new macronutrients
    user_info['protein_intake'], user_info['carb_intake'], user_info['fat_intake'] = calculate_macros(
        user_info['daily_calories'], user_info['goal']
    )

    exclude_str = ",".join(filter(None, [user_info["allergies"], user_info["foods_to_avoid"]]))

    params = {
        "apiKey": API_KEY,
        "timeFrame": "day" if diet_type == "single" else "week",
        "targetCalories": user_info['daily_calories'],
        "diet": user_info["diet"] if user_info["diet"] != "none" else "",
        "exclude": exclude_str,
        "cuisine": user_info["cuisine"] if user_info["cuisine"] != "none" else "",
        "maxReadyTime": 30 if user_info["cooking_time"] == "quick" else 45 if user_info["cooking_time"] == "medium" else "",
        "minProtein": user_info["protein_intake"],
        "minCarbs": user_info["carb_intake"],
        "maxFat": user_info["fat_intake"],
        "minIron": 10 if "iron" in user_info["micronutrient_focus"] else "",
        "minCalcium": 800 if "calcium" in user_info["micronutrient_focus"] else "",
        "minVitaminC": 75 if "vitamin c" in user_info["micronutrient_focus"] else "",
        "minVitaminD": 15 if "vitamin d" in user_info["micronutrient_focus"] else "",
        "minZinc": 8 if "zinc" in user_info["micronutrient_focus"] else "",
        "minMagnesium": 300 if "magnesium" in user_info["micronutrient_focus"] else "",
    }

    response = requests.get("https://api.spoonacular.com/mealplanner/generate", params=params)
    data = response.json()

    if diet_type == "single":
        new_meals = [data["meals"][i]["title"] for i in range(3)]
        cursor.execute("""
            UPDATE single_day_diet SET breakfast = ?, lunch = ?, dinner = ?, snacks = NULL WHERE diet_id = ?
        """, (*new_meals, diet_id))
    
        print("\n🍽️ **Updated Single-Day Diet Plan:**")
        print(f"🍛 Breakfast: {new_meals[0]}")
        print(f"🍱 Lunch: {new_meals[1]}")
        print(f"🍽️ Dinner: {new_meals[2]}")
    
    else:
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        new_weekly_meals = [", ".join([meal["title"] for meal in data["week"][day]["meals"]]) for day in days]

        cursor.execute("""
            UPDATE weekly_diet SET monday = ?, tuesday = ?, wednesday = ?, thursday = ?, 
            friday = ?, saturday = ?, sunday = ? WHERE diet_id = ?
        """, (*new_weekly_meals, diet_id))

        print("\n🍽️ **Updated Weekly Diet Plan:**")
        for i, day in enumerate(days):
            print(f"📅 {day.capitalize()}: {new_weekly_meals[i]}")


    # Process response and update only selected fields
    if diet_type == "single":
        cursor.execute("SELECT breakfast, lunch, dinner, snacks FROM single_day_diet WHERE diet_id=?", (diet_id,))
        current_meals = cursor.fetchone()

        # Extract new meals based on existing structure
        new_meals = [None] * 4
        for i, meal in enumerate(current_meals):
            if meal:
                new_meals[i] = data["meals"][i]["title"] if i < len(data["meals"]) else None

        # Update only the existing meals
        cursor.execute("""
            UPDATE single_day_diet SET breakfast = ?, lunch = ?, dinner = ?, snacks = ? 
            WHERE diet_id = ?
        """, (*new_meals, diet_id))

    else:
        cursor.execute("SELECT monday, tuesday, wednesday, thursday, friday, saturday, sunday FROM weekly_diet WHERE diet_id=?", (diet_id,))
        current_meals = cursor.fetchone()

        # Extract new weekly meals while preserving original structure
        new_weekly_meals = []
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

        for i, meals in enumerate(current_meals):
            if meals:
                new_meals = [meal["title"] for meal in data["week"][days[i]]["meals"][:len(meals.split(", "))]]
                new_weekly_meals.append(", ".join(new_meals))
            else:
                new_weekly_meals.append(None)

        cursor.execute("""
            UPDATE weekly_diet SET monday = ?, tuesday = ?, wednesday = ?, thursday = ?, friday = ?, saturday = ?, sunday = ?
            WHERE diet_id = ?
        """, (*new_weekly_meals, diet_id))

    conn.commit()
    print("\n✅ Diet plan successfully recalculated and updated!")



# Function to export diet plan
def export_diet_plan(user):
    cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
    user_id = cursor.fetchone()[0]
    
    # Fetch latest user information
    cursor.execute("""
        SELECT * FROM user_information 
        WHERE first_name=? AND last_name=?
        ORDER BY info_id DESC LIMIT 1
    """, (user[1], user[2]))
    user_info = cursor.fetchone()
    
    # Fetch all diet plans
    cursor.execute("SELECT * FROM single_day_diet WHERE user_id=?", (user_id,))
    single_plans = cursor.fetchall()
    
    cursor.execute("SELECT * FROM weekly_diet WHERE user_id=?", (user_id,))
    weekly_plans = cursor.fetchall()
    
    # Create filename
    filename = f"{user[1]}_{user[2]}.txt".lower()
    
    with open(filename, "w") as f:
        if user_info:
            f.write("=== USER PROFILE ===\n")
            fields = [
                "Age", "Gender", "Weight (kg)", "Height (cm)", "BMI", "BMI Category",
                "Activity Level", "Goal", "Daily Calories", "Protein (g)", "Carbs (g)", 
                "Fat (g)", "Health Conditions", "Diet Restrictions", "Allergies",
                "Excluded Ingredients", "Preferred Cuisine", "Meals Per Day",
                "Cooking Time Preference", "Water Intake (L)", "Sugar Preference",
                "Spice Level", "Micronutrient Focus", "Dairy Free"
            ]
            
            for field, value in zip(fields, user_info[3:]):  # Skip ID and names
                if field == "Micronutrient Focus" and value != "none":
                    f.write(f"{field}:\n")
                    try:
                        micronutrients = eval(value)
                        for nutrient, amount in micronutrients.items():
                            unit = "mg" if nutrient != "vitamin d" else "µg"
                            f.write(f"  - {nutrient.capitalize()}: {amount}{unit}\n")
                    except:
                        f.write("  Error parsing micronutrients\n")
                else:
                    f.write(f"{field}: {value}\n")
        
        f.write("\n\n\n=== SINGLE-DAY DIET PLANS ===\n")
        
        # Write Single-Day Plans
        if single_plans:
            for plan in single_plans:
                f.write(f"\nPlan created at: {plan[2]}\n")
                f.write(f"Breakfast: {plan[3] or 'Not specified'}\n")
                f.write(f"Lunch: {plan[4] or 'Not specified'}\n")
                f.write(f"Dinner: {plan[5] or 'Not specified'}\n")
                f.write(f"Snacks: {plan[6] or 'Not specified'}\n")
                f.write("-" * 40 + "\n")
        else:
            f.write("\nNo single-day diet plans found\n")
        
        f.write("\n\n\n=== WEEKLY DIET PLANS ===\n")
        
        # Write Weekly Plans
        if weekly_plans:
            for plan in weekly_plans:
                f.write(f"\nPlan created at: {plan[2]}\n")
                days = ["Monday", "Tuesday", "Wednesday", "Thursday", 
                       "Friday", "Saturday", "Sunday"]
                for i, day in enumerate(days, start=3):
                    f.write(f"{day}: {plan[i] or 'Not specified'}\n")
                f.write("-" * 40 + "\n")
        else:
            f.write("\nNo weekly diet plans found\n")
    
    print(f"✅ Data exported successfully to {filename}!")


# Function to track daily meals 
def track_daily_meals(user):
    cursor.execute("SELECT u_id FROM user_details WHERE u_email=?", (user[3],))
    user_id = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM single_day_diet WHERE user_id=? ORDER BY diet_id DESC LIMIT 1", (user_id,))
    diet_plan = cursor.fetchone()
    print(f"Diet plan fetched: {diet_plan}")

    if not diet_plan:
        print("⚠️ No saved diet plan found! Please create a diet plan first.")
        # Prompt the user to create a diet plan
        create_diet_option = input("Would you like to create a diet plan now? (yes/no): ").strip().lower()
        if create_diet_option == "yes":
            create_diet_plan(user)
        else:
            print("Returning to the dashboard...")
        return

    # Fetch the user's planned calorie intake from the user_information table
    cursor.execute("SELECT daily_calories, protein_intake, carb_intake, fat_intake, water_intake FROM user_information WHERE first_name=? AND last_name=? ORDER BY info_id DESC LIMIT 1", (user[1], user[2]))
    user_info = cursor.fetchone()

    if not user_info:
        print("⚠️ No user information found! Please create a diet plan first.")
        return

    planned_calories = user_info[0]
    planned_protein = user_info[1]
    planned_carbs = user_info[2]
    planned_fat = user_info[3]
    planned_water_intake = user_info[4]

    if planned_water_intake == "none":
        planned_water_intake = "3"

    meals = {"Breakfast": None, "Lunch": None, "Snacks": None, "Dinner": None}
    for i, meal_type in enumerate(meals.keys(), start=3):
        meals[meal_type] = diet_plan[i] if diet_plan[i] else "Not Planned"

    actual_meals = {}
    actual_calories = {}
    actual_protein = {}
    actual_carbs = {}
    actual_fat = {}

    for meal_type in meals:
        actual_meals[meal_type] = input(f"Enter what you ate for {meal_type} (or press Enter to skip): ").strip() or "Not Logged"
        if actual_meals[meal_type] != "Not Logged":
            actual_calories[meal_type] = int(input(f"Enter calories for {meal_type}: "))
            actual_protein[meal_type] = int(input(f"Enter protein (g) for {meal_type}: "))
            actual_carbs[meal_type] = int(input(f"Enter carbs (g) for {meal_type}: "))
            actual_fat[meal_type] = int(input(f"Enter fat (g) for {meal_type}: "))
        else:
            actual_calories[meal_type] = 0
            actual_protein[meal_type] = 0
            actual_carbs[meal_type] = 0
            actual_fat[meal_type] = 0

    # Calculate total calories
    total_actual_calories = sum(actual_calories.values())
    total_actual_protein = sum(actual_protein.values())
    total_actual_carbs = sum(actual_carbs.values())
    total_actual_fat = sum(actual_fat.values())

    # Water intake tracking
    water_intake = float(input("Enter your daily water intake in liters (e.g., 2.5): "))

    # Meal completion status
    completed_meals = sum(1 for meal in actual_meals.values() if meal != "Not Logged")
    total_meals = len(meals)
    completion_percentage = (completed_meals / total_meals) * 100

    # Display meal comparison
    print("\n📊 Meal Comparison:")
    for meal_type in meals:
        print(f"{meal_type}: \n  Planned: {meals[meal_type]}\n  Actual: {actual_meals[meal_type]}\n")

    # Display macronutrient comparison
    print("\n💪 Macronutrient Comparison:")
    print(f"🥩 Protein: Planned: {planned_protein}g, Actual: {total_actual_protein}g")
    print(f"🍞 Carbs: Planned: {planned_carbs}g, Actual: {total_actual_carbs}g")
    print(f"🛢️ Fat: Planned: {planned_fat}g, Actual: {total_actual_fat}g")

    # Display water intake comparison
    print(f"\n💧 Water Intake: Actual: {water_intake}L, Recommended: {planned_water_intake}L")

    # Display meal completion status
    print(f"\n✅ Meal Completion: {completed_meals}/{total_meals} meals completed ({completion_percentage:.2f}%)")

    # Plotting the data
    plt.figure(figsize=(12, 8))

    # Calorie comparison
    plt.subplot(2, 2, 1)
    plt.bar(["Planned", "Actual"], [planned_calories, total_actual_calories], color=["blue", "orange"])
    plt.xlabel("Type")
    plt.ylabel("Calories")
    plt.title("Planned vs. Actual Calorie Intake")

    # Macronutrient comparison
    plt.subplot(2, 2, 2)
    macronutrients = ["Protein", "Carbs", "Fat"]
    planned_macros = [planned_protein, planned_carbs, planned_fat]
    actual_macros = [total_actual_protein, total_actual_carbs, total_actual_fat]
    x = range(len(macronutrients))
    plt.bar(x, planned_macros, width=0.4, label="Planned", color="blue")
    plt.bar([i + 0.4 for i in x], actual_macros, width=0.4, label="Actual", color="orange")
    plt.xticks([i + 0.2 for i in x], macronutrients)
    plt.xlabel("Macronutrients")
    plt.ylabel("Grams")
    plt.title("Planned vs. Actual Macronutrient Intake")
    plt.legend()

    # Water intake comparison
    plt.subplot(2, 2, 3)
    plt.bar(["Actual", "Recommended"], [water_intake, float(planned_water_intake)], color=["orange", "blue"])
    plt.xlabel("Type")
    plt.ylabel("Liters")
    plt.title("Actual vs. Recommended Water Intake")

    # Meal completion status
    plt.subplot(2, 2, 4)
    plt.bar(["Completed", "Skipped"], [completed_meals, total_meals - completed_meals], color=["green", "red"])
    plt.xlabel("Status")
    plt.ylabel("Number of Meals")
    plt.title("Meal Completion Status")

    plt.tight_layout()
    plt.show()


# Function to show nutritional insights
def nutritional_insights(user):

    # Fetch the latest user information
    cursor.execute("""
        SELECT age, gender, weight, height, bmi, bmi_category, daily_calories, 
               protein_intake, carb_intake, fat_intake, micronutrient_focus 
        FROM user_information 
        WHERE first_name=? AND last_name=? 
        ORDER BY info_id DESC LIMIT 1
    """, (user[1], user[2]))
    user_info = cursor.fetchone()
    
    if not user_info:
        print("⚠️ No user information found! Please create a diet plan first.")
        return
    
    # Unpack user info
    (age, gender, weight, height, bmi, bmi_category, daily_calories, 
     protein, carbs, fat, micronutrient_data) = user_info

    # Create subplots
    plt.figure(figsize=(12, 6))
    
    # Macronutrient Pie Chart
    plt.subplot(1, 2, 1)
    protein_cal = protein * 4
    carbs_cal = carbs * 4
    fat_cal = fat * 9
    
    labels = ['Protein', 'Carbohydrates', 'Fat']
    sizes = [protein_cal, carbs_cal, fat_cal]
    colors = ['#ff9999', '#66b3ff', '#99ff99']
    
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    plt.title('Macronutrient Distribution')

    # Micronutrient Pie Chart
    plt.subplot(1, 2, 2)
    try:
        micronutrients = eval(micronutrient_data) if micronutrient_data != "none" else {}
        
        if micronutrients:
            labels = [nutrient.capitalize() for nutrient in micronutrients.keys()]
            sizes = micronutrients.values()
            colors = ['#ffb3e6', '#c2c2f0', '#ffcc99', '#9cd2d3', '#d4ffb2', '#ff9e9e']
            
            plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            plt.title('Micronutrient Focus Distribution')
        else:
            plt.text(0.5, 0.5, 'No micronutrient data available', 
                    ha='center', va='center', fontsize=12)
            plt.title('Micronutrient Focus')
    except:
        plt.text(0.5, 0.5, 'Error loading micronutrient data', 
                ha='center', va='center', fontsize=12, color='red')
        plt.title('Micronutrient Focus')

    plt.tight_layout()
    plt.show()
    
    # Textual Insights
    print(f"\n📈 Nutritional Insights for {user[1]}:")
    print(f"🔸 Daily Calorie Goal: {daily_calories} kcal")
    print(f"🔹 Current BMI: {bmi:.1f} ({bmi_category})")
    print("\n💡 Recommendations:")
    
    if micronutrient_data and micronutrient_data != "none":
        print("\n🔬 Micronutrient Focus Summary:")
        for nutrient, value in eval(micronutrient_data).items():
            unit = "mg" if nutrient != "vitamin d" else "µg"
            print(f"- {nutrient.capitalize()}: {value}{unit}")



# Main Menu
while True:
    print("\n1. Signup\n2. Login\n3. Exit")
    choice = input("Enter your choice: ")

    if choice == "1":
        signup()
    elif choice == "2":
        login()
    elif choice == "3":
        print("Goodbye! 👋")
        break
    else:
        print("Invalid choice! Please enter 1, 2, or 3.")

# Close the database connection
conn.close()
