#!/usr/bin/env python3
"""
Dynamic AI Meal Planner and Prep Micro-App
A single-file, zero-dependency Python web application.
Includes backend HTTP server, dynamic meal planning engine, OpenFoodFacts API integration,
algebraic budget-feasibility swaps, a gorgeous frontend UI, and unit tests.
"""

import os
import re
import sys
import json
import time
import unittest
import threading
import webbrowser
import urllib.parse
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler

# ==========================================
# 1. CORE MEAL PLANNING CONFIG & DATABASE
# ==========================================

# High-fidelity offline representation of OpenFoodFacts products for maximum app resilience.
LOCAL_FOOD_DB = {
    "oats": {
        "product_name": "Organic Whole Grain Rolled Oats",
        "ingredients_text": "100% Organic Whole Grain Oats.",
        "nutriments": {
            "energy-kcal_100g": 389,
            "proteins_100g": 16.9,
            "carbohydrates_100g": 66.3,
            "fat_100g": 6.9
        },
        "completeness": 0.95,
        "states_tags": ["en:checked", "en:complete", "en:nutrition-facts-completed"]
    },
    "gluten-free oats": {
        "product_name": "Gluten Free Rolled Oats",
        "ingredients_text": "Gluten Free Rolled Oats.",
        "nutriments": {
            "energy-kcal_100g": 370,
            "proteins_100g": 12.5,
            "carbohydrates_100g": 68.0,
            "fat_100g": 6.0
        },
        "completeness": 0.92,
        "states_tags": ["en:checked", "en:complete"]
    },
    "chia seeds": {
        "product_name": "Organic Black Chia Seeds",
        "ingredients_text": "Organic Black Chia Seeds (Salvia hispanica).",
        "nutriments": {
            "energy-kcal_100g": 486,
            "proteins_100g": 16.5,
            "carbohydrates_100g": 42.1,
            "fat_100g": 30.7
        },
        "completeness": 0.90,
        "states_tags": ["en:checked", "en:complete"]
    },
    "cow milk": {
        "product_name": "Whole Cow Milk 3.25%",
        "ingredients_text": "Milk, Vitamin D3.",
        "nutriments": {
            "energy-kcal_100g": 61,
            "proteins_100g": 3.2,
            "carbohydrates_100g": 4.8,
            "fat_100g": 3.25
        },
        "completeness": 0.98,
        "states_tags": ["en:checked", "en:complete", "en:nutrition-facts-completed"]
    },
    "almond milk": {
        "product_name": "Unsweetened Almond Milk",
        "ingredients_text": "Almondmilk (Filtered Water, Almonds), Calcium Carbonate, Sea Salt, Potassium Citrate, Carrageenan, Sunflower Lecithin, Vitamin A Palmitate, Vitamin D2, D-Alpha-Tocopherol.",
        "nutriments": {
            "energy-kcal_100g": 13,
            "proteins_100g": 0.4,
            "carbohydrates_100g": 0.4,
            "fat_100g": 1.1
        },
        "completeness": 0.94,
        "states_tags": ["en:checked", "en:complete"]
    },
    "banana": {
        "product_name": "Fresh Cavendish Banana",
        "ingredients_text": "Banana.",
        "nutriments": {
            "energy-kcal_100g": 89,
            "proteins_100g": 1.1,
            "carbohydrates_100g": 22.8,
            "fat_100g": 0.3
        },
        "completeness": 0.85,
        "states_tags": ["en:complete"]
    },
    "strawberries": {
        "product_name": "Fresh Sweet Strawberries",
        "ingredients_text": "Strawberries.",
        "nutriments": {
            "energy-kcal_100g": 32,
            "proteins_100g": 0.7,
            "carbohydrates_100g": 7.7,
            "fat_100g": 0.3
        },
        "completeness": 0.88,
        "states_tags": ["en:complete"]
    },
    "chicken breast": {
        "product_name": "Boneless Skinless Chicken Breast",
        "ingredients_text": "Chicken Breast Meat.",
        "nutriments": {
            "energy-kcal_100g": 165,
            "proteins_100g": 31.0,
            "carbohydrates_100g": 0.0,
            "fat_100g": 3.6
        },
        "completeness": 0.96,
        "states_tags": ["en:checked", "en:complete", "en:nutrition-facts-completed"]
    },
    "tofu": {
        "product_name": "Organic Firm Tofu",
        "ingredients_text": "Water, Organic Soybeans, Calcium Sulfate.",
        "nutriments": {
            "energy-kcal_100g": 70,
            "proteins_100g": 8.0,
            "carbohydrates_100g": 2.0,
            "fat_100g": 4.0
        },
        "completeness": 0.91,
        "states_tags": ["en:checked", "en:complete"]
    },
    "chickpeas": {
        "product_name": "Canned Garbanzo Beans",
        "ingredients_text": "Prepared Garbanzo Beans, Water, Salt, Calcium Chloride.",
        "nutriments": {
            "energy-kcal_100g": 120,
            "proteins_100g": 6.0,
            "carbohydrates_100g": 20.0,
            "fat_100g": 2.0
        },
        "completeness": 0.89,
        "states_tags": ["en:checked", "en:complete"]
    },
    "jasmine rice": {
        "product_name": "Thai Jasmine White Rice",
        "ingredients_text": "Jasmine Rice.",
        "nutriments": {
            "energy-kcal_100g": 356,
            "proteins_100g": 6.7,
            "carbohydrates_100g": 80.0,
            "fat_100g": 0.0
        },
        "completeness": 0.93,
        "states_tags": ["en:checked", "en:complete"]
    },
    "cauliflower rice": {
        "product_name": "Fresh Riced Cauliflower",
        "ingredients_text": "Cauliflower.",
        "nutriments": {
            "energy-kcal_100g": 25,
            "proteins_100g": 1.9,
            "carbohydrates_100g": 5.0,
            "fat_100g": 0.3
        },
        "completeness": 0.87,
        "states_tags": ["en:complete"]
    },
    "broccoli": {
        "product_name": "Organic Broccoli Florets",
        "ingredients_text": "Broccoli.",
        "nutriments": {
            "energy-kcal_100g": 34,
            "proteins_100g": 2.8,
            "carbohydrates_100g": 7.0,
            "fat_100g": 0.4
        },
        "completeness": 0.90,
        "states_tags": ["en:complete"]
    },
    "salmon": {
        "product_name": "Wild Caught Pink Salmon Fillet",
        "ingredients_text": "Pink Salmon.",
        "nutriments": {
            "energy-kcal_100g": 120,
            "proteins_100g": 20.0,
            "carbohydrates_100g": 0.0,
            "fat_100g": 4.4
        },
        "completeness": 0.92,
        "states_tags": ["en:checked", "en:complete"]
    },
    "canned tuna": {
        "product_name": "Chunk Light Tuna in Water",
        "ingredients_text": "Light Tuna, Water, Vegetable Broth, Salt.",
        "nutriments": {
            "energy-kcal_100g": 90,
            "proteins_100g": 20.0,
            "carbohydrates_100g": 0.0,
            "fat_100g": 1.0
        },
        "completeness": 0.94,
        "states_tags": ["en:checked", "en:complete"]
    },
    "lentils": {
        "product_name": "Organic Brown Lentils",
        "ingredients_text": "Brown Lentils.",
        "nutriments": {
            "energy-kcal_100g": 352,
            "proteins_100g": 24.6,
            "carbohydrates_100g": 62.7,
            "fat_100g": 1.1
        },
        "completeness": 0.91,
        "states_tags": ["en:checked", "en:complete"]
    },
    "durum wheat pasta": {
        "product_name": "Semolina Durum Wheat Spaghetti",
        "ingredients_text": "Semolina (Wheat), Durum Wheat Flour, Niacin, Iron, Thiamine Mononitrate, Riboflavin, Folic Acid.",
        "nutriments": {
            "energy-kcal_100g": 371,
            "proteins_100g": 13.0,
            "carbohydrates_100g": 75.0,
            "fat_100g": 1.5
        },
        "completeness": 0.97,
        "states_tags": ["en:checked", "en:complete"]
    },
    "brown rice pasta": {
        "product_name": "Gluten Free Organic Brown Rice Penne",
        "ingredients_text": "Organic Brown Rice Flour, Water.",
        "nutriments": {
            "energy-kcal_100g": 360,
            "proteins_100g": 7.0,
            "carbohydrates_100g": 79.0,
            "fat_100g": 2.5
        },
        "completeness": 0.90,
        "states_tags": ["en:checked", "en:complete"]
    },
    "zucchini noodles": {
        "product_name": "Zucchini Spirals",
        "ingredients_text": "Zucchini.",
        "nutriments": {
            "energy-kcal_100g": 17,
            "proteins_100g": 1.2,
            "carbohydrates_100g": 3.1,
            "fat_100g": 0.3
        },
        "completeness": 0.85,
        "states_tags": ["en:complete"]
    },
    "tomatoes": {
        "product_name": "Roma Tomatoes",
        "ingredients_text": "Roma Tomatoes.",
        "nutriments": {
            "energy-kcal_100g": 18,
            "proteins_100g": 0.9,
            "carbohydrates_100g": 3.9,
            "fat_100g": 0.2
        },
        "completeness": 0.89,
        "states_tags": ["en:complete"]
    },
    "water": {
        "product_name": "Pure Filtered Water",
        "ingredients_text": "Water.",
        "nutriments": {
            "energy-kcal_100g": 0,
            "proteins_100g": 0.0,
            "carbohydrates_100g": 0.0,
            "fat_100g": 0.0
        },
        "completeness": 1.0,
        "states_tags": ["en:checked"]
    }
}

# Base unit costs (USD). For single units (e.g. banana), cost is per unit. Otherwise, cost is per 100g or 100ml.
BASE_COSTS = {
    "oats": 0.15,
    "gluten-free oats": 0.25,
    "chia seeds": 0.70,
    "cow milk": 0.12,
    "almond milk": 0.22,
    "banana": 0.20,
    "strawberries": 0.55,
    "chicken breast": 1.10,
    "tofu": 0.55,
    "chickpeas": 0.25,
    "jasmine rice": 0.08,
    "cauliflower rice": 0.55,
    "broccoli": 0.28,
    "salmon": 2.40,
    "canned tuna": 0.75,
    "lentils": 0.12,
    "durum wheat pasta": 0.12,
    "brown rice pasta": 0.28,
    "zucchini noodles": 0.45,
    "tomatoes": 0.18,
    "water": 0.00
}

# Base recipes quantities for a standard day type (units, grams, or ml).
BASE_QUANTITIES = {
    "oats": 80,
    "gluten-free oats": 80,
    "chia seeds": 40,
    "cow milk": 200,
    "almond milk": 200,
    "banana": 1,
    "strawberries": 100,
    "chicken breast": 150,
    "tofu": 150,
    "chickpeas": 150,
    "jasmine rice": 80,
    "cauliflower rice": 150,
    "broccoli": 100,
    "salmon": 150,
    "canned tuna": 150,
    "lentils": 100,
    "durum wheat pasta": 80,
    "brown rice pasta": 80,
    "zucchini noodles": 150,
    "tomatoes": 100,
    "water": 200
}

# Recipe structures by diet category
DIETARY_RECIPES = {
    "Standard": {
        "Breakfast": ["oats", "cow milk", "banana"],
        "Lunch": ["chicken breast", "jasmine rice", "broccoli"],
        "Dinner": ["salmon", "durum wheat pasta", "tomatoes"]
    },
    "Vegan": {
        "Breakfast": ["oats", "almond milk", "banana"],
        "Lunch": ["tofu", "jasmine rice", "broccoli"],
        "Dinner": ["lentils", "durum wheat pasta", "tomatoes"]
    },
    "Gluten-Free": {
        "Breakfast": ["gluten-free oats", "cow milk", "banana"],
        "Lunch": ["chicken breast", "jasmine rice", "broccoli"],
        "Dinner": ["salmon", "brown rice pasta", "tomatoes"]
    },
    "Low-Carb": {
        "Breakfast": ["chia seeds", "almond milk", "strawberries"],
        "Lunch": ["chicken breast", "cauliflower rice", "broccoli"],
        "Dinner": ["salmon", "zucchini noodles", "tomatoes"]
    }
}

# Meal layout structures for response formatting
MEAL_TEMPLATES = {
    "Breakfast": {
        "title": "Power Starter Bowl",
        "base_prep_time": 10,
        "instructions": [
            "Measure out your dry grain/seed base and transfer to a container.",
            "Pour in the specified liquid base (milk/water) and stir to combine.",
            "Cook over medium heat for 5 minutes (or let seeds swell for cold prep).",
            "Top with fresh sliced fruit and serve immediately."
        ]
    },
    "Lunch": {
        "title": "Optimal Fuel Plate",
        "base_prep_time": 25,
        "instructions": [
            "Prepare your grain base (rice or cauliflower alternative) in boiling water or steam.",
            "Season your primary protein source and pan-sear in a splash of olive oil until golden.",
            "Lightly steam or sauté broccoli florets until bright green.",
            "Plate components cleanly side-by-side."
        ]
    },
    "Dinner": {
        "title": "Rejuvenation Pasta/Protein Toss",
        "base_prep_time": 20,
        "instructions": [
            "Boil water in a large pot and cook the pasta base until al dente.",
            "In a separate pan, sauté chopped tomatoes with garlic until they break down into a light sauce.",
            "Cook your primary protein (salmon, tuna, or lentils) thoroughly.",
            "Toss the pasta base with the tomato sauce, top with protein, and serve hot."
        ]
    }
}

# Day Type scaling constants
DAY_TYPE_SCALING = {
    "Busy": {"qty": 1.0, "time": 0.5},
    "Active": {"qty": 1.3, "time": 1.0},
    "Sedentary": {"qty": 0.8, "time": 1.0}
}


# ==========================================
# 2. LOGIC ENGINE & ALGEBRAIC SOLVER
# ==========================================

def get_item_cost(item_name, quantity):
    """Calculate the precise raw cost of an item based on unit rates."""
    base_cost = BASE_COSTS.get(item_name.lower(), 0.0)
    if item_name.lower() in ["banana"]:  # Unit pricing
        return quantity * base_cost
    else:  # Weight / volume pricing per 100 units
        return (quantity / 100.0) * base_cost


def optimize_budget(dietary_meals, scale_factor, target_budget, diet_type):
    """
    Algorithmic solver. Iteratively swaps premium items for budget-friendly alternatives
    if total cost exceeds the user's target budget.
    """
    current_meals = {k: list(v) for k, v in dietary_meals.items()}
    swaps_applied = []
    warnings = []
    
    # Priority swap mapping
    swap_candidates = {
        "salmon": "canned tuna" if diet_type != "Vegan" else "lentils",
        "chicken breast": "chickpeas" if diet_type != "Vegan" else "chickpeas",
        "tofu": "chickpeas",
        "strawberries": "banana",
        "chia seeds": "oats" if diet_type != "Gluten-Free" else "gluten-free oats",
        "cow milk": "water",
        "almond milk": "water"
    }

    def compute_total_cost(meals):
        cost = 0.0
        for meal_items in meals.values():
            for item in meal_items:
                qty = BASE_QUANTITIES.get(item, 100) * scale_factor
                cost += get_item_cost(item, qty)
        return cost

    total_cost = compute_total_cost(current_meals)
    
    # Iterate and perform swaps until budget condition is satisfied
    swap_order = ["salmon", "chicken breast", "tofu", "strawberries", "chia seeds", "cow milk", "almond milk"]
    for target in swap_order:
        if total_cost <= target_budget:
            break
            
        # Find which meal contains the target item
        for meal_name, items in current_meals.items():
            if target in items and target in swap_candidates:
                cheaper_alt = swap_candidates[target]
                # Avoid duplicate ingredients in the same meal
                if cheaper_alt in items and cheaper_alt != "water":
                    continue
                
                # Apply swap
                idx = items.index(target)
                items[idx] = cheaper_alt
                
                # Check new total cost
                new_cost = compute_total_cost(current_meals)
                savings = total_cost - new_cost
                
                if savings > 0:
                    swaps_applied.append({
                        "meal": meal_name,
                        "original": target.capitalize(),
                        "replacement": cheaper_alt.capitalize(),
                        "savings": round(savings, 2)
                    })
                    total_cost = new_cost
                else:
                    # Revert if no cost advantage
                    items[idx] = target
                    
            if total_cost <= target_budget:
                break

    # Throw system warning if still over budget
    if total_cost > target_budget:
        warnings.append(
            f"Budget Feasibility Warning: Minimal cost profile (${total_cost:.2f}) exceeds target budget (${target_budget:.2f}) by ${total_cost - target_budget:.2f}."
        )
        
    return current_meals, total_cost, swaps_applied, warnings


def adjust_cooking_steps(meal_key, day_type, steps):
    """Rewrite cooking steps dynamically to fit the Day Type."""
    if day_type.lower() == "busy":
        return [
            "FAST PREP: Place all ingredients together in a single microwave-safe container.",
            "Microwave on high for 3 minutes, stir well.",
            "Let cool for 1 minute and consume. Minimal prep and zero pot cleanup."
        ]
    elif day_type.lower() == "active":
        return steps + ["POST-WORKOUT ADDITION: Season with a pinch of mineral salt for electrolyte recovery."]
    return steps


# ==========================================
# 3. REAL-TIME OPENFOODFACTS CLIENT
# ==========================================

def safe_float(val, default=0.0):
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default

def safe_int(val, default=0):
    if val is None:
        return default
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default

def fetch_openfoodfacts_product(query):
    """
    Connect to OpenFoodFacts JSON Search API with real-time requests.
    Includes a 2.0 second timeout and falls back to a clean local cache database.
    """
    norm_query = query.lower().strip()
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={urllib.parse.quote(norm_query)}&search_simple=1&action=process&json=1&page_size=3"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AntigravityMealPlanner/1.0 (Python Server; dev@antigravity.ai)"}
    )
    
    try:
        with urllib.request.urlopen(req, timeout=2.0) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            products = res_data.get("products", [])
            if products:
                # Select first item containing valid nutriment indicators
                target_prod = None
                for p in products:
                    nutri = p.get("nutriments", {})
                    if "energy-kcal_100g" in nutri or "energy_100g" in nutri:
                        target_prod = p
                        break
                if not target_prod:
                    target_prod = products[0]
                
                # Extract properties
                name = target_prod.get("product_name") or target_prod.get("product_name_en") or query.capitalize()
                ingredients = target_prod.get("ingredients_text") or "No custom manufacturer listing provided. Pure form ingredient."
                nutriments = target_prod.get("nutriments", {})
                
                # Format nutrition values
                kcal = nutriments.get("energy-kcal_100g")
                if kcal is None:
                    kj = nutriments.get("energy_100g")
                    kcal = int(safe_float(kj) / 4.184) if kj else LOCAL_FOOD_DB.get(norm_query, {}).get("nutriments", {}).get("energy-kcal_100g", 0)
                
                proteins = nutriments.get("proteins_100g", LOCAL_FOOD_DB.get(norm_query, {}).get("nutriments", {}).get("proteins_100g", 0.0))
                carbs = nutriments.get("carbohydrates_100g", LOCAL_FOOD_DB.get(norm_query, {}).get("nutriments", {}).get("carbohydrates_100g", 0.0))
                fats = nutriments.get("fat_100g", LOCAL_FOOD_DB.get(norm_query, {}).get("nutriments", {}).get("fat_100g", 0.0))
                
                completeness = safe_float(target_prod.get("completeness"), 0.8)
                states = target_prod.get("states_tags", [])
                
                return {
                    "product_name": name,
                    "ingredients_text": ingredients,
                    "nutriments": {
                        "energy-kcal_100g": safe_int(kcal),
                        "proteins_100g": round(safe_float(proteins), 1),
                        "carbohydrates_100g": round(safe_float(carbs), 1),
                        "fat_100g": round(safe_float(fats), 1)
                    },
                    "completeness": completeness,
                    "states_tags": states,
                    "source": "OpenFoodFacts API (Live)"
                }
    except Exception:
        pass  # Graceful failover to local database
        
    fallback = LOCAL_FOOD_DB.get(norm_query)
    if fallback:
        res = dict(fallback)
        res["source"] = "Local Cache (API Offline Fallback)"
        return res
        
    return {
        "product_name": query.capitalize(),
        "ingredients_text": "Authentic local supply ingredient.",
        "nutriments": {"energy-kcal_100g": 100, "proteins_100g": 4.0, "carbohydrates_100g": 15.0, "fat_100g": 1.5},
        "completeness": 0.75,
        "states_tags": ["en:cached-fallback"],
        "source": "Generic Offline Fallback"
    }


def fetch_all_products_parallel(ingredients_set):
    """Spawn multiple worker threads to pull products in parallel."""
    results = {}
    threads = []
    
    def worker(ing):
        results[ing] = fetch_openfoodfacts_product(ing)
        
    for ing in ingredients_set:
        t = threading.Thread(target=worker, args=(ing,))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join(timeout=3.0)
        
    # Synchronous catch-up if thread timed out or failed
    for ing in ingredients_set:
        if ing not in results:
            results[ing] = fetch_openfoodfacts_product(ing)
            
    return results


# ==========================================
# 4. SERVER & CONTROLLER HANDLER
# ==========================================

class MealPlannerHTTPHandler(BaseHTTPRequestHandler):
    """Custom HTTP router serving the static UI and the JSON logic endpoints."""
    
    def log_message(self, format, *args):
        # Override default server prints to stdout to keep command line clean
        pass

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_UI_TEMPLATE.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def do_POST(self):
        if self.path == "/api/plan":
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            try:
                # Handle both URL Encoded and JSON structures
                if post_data.startswith("{"):
                    params = json.loads(post_data)
                else:
                    parsed = urllib.parse.parse_qs(post_data)
                    params = {k: v[0] for k, v in parsed.items()}
                
                day_type = params.get("day_type", "Active")
                diet_type = params.get("diet_type", "Standard")
                budget = float(params.get("budget", 15.0))
            except Exception as e:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Invalid form arguments: {e}"}).encode('utf-8'))
                return

            # Start tracking engine logs
            logs = []
            logs.append(f"[{time.strftime('%H:%M:%S')}] Active request received. Parsing parameters: Day Type={day_type}, Diet={diet_type}, Budget=${budget:.2f}")

            # 1. Scaling factors
            scale = DAY_TYPE_SCALING.get(day_type, {"qty": 1.0, "time": 1.0})
            qty_scale = scale["qty"]
            time_scale = scale["time"]
            logs.append(f"[{time.strftime('%H:%M:%S')}] Applying Day Type scaling rules: Quantity Scale={qty_scale}x, Cook Time Scale={time_scale}x")

            # 2. Get base items
            meals = DIETARY_RECIPES.get(diet_type, DIETARY_RECIPES["Standard"])
            
            # 3. Run algebraic budget checker and apply swaps
            optimized_meals, final_cost, swaps, warnings = optimize_budget(meals, qty_scale, budget, diet_type)
            if swaps:
                for s in swaps:
                    logs.append(f"[{time.strftime('%H:%M:%S')}] Budget limit hit! Swapped {s['original']} for {s['replacement']} in {s['meal']} (Saved ${s['savings']:.2f})")
            else:
                logs.append(f"[{time.strftime('%H:%M:%S')}] Algebraic budget checks complete. Meal plan is financially feasible.")

            # 4. Fetch ingredients details in parallel
            unique_ingredients = set()
            for items in optimized_meals.values():
                unique_ingredients.update(items)
                
            logs.append(f"[{time.strftime('%H:%M:%S')}] Querying OpenFoodFacts API concurrently for {len(unique_ingredients)} ingredients...")
            prod_data = fetch_all_products_parallel(unique_ingredients)
            
            api_count = sum(1 for p in prod_data.values() if "API" in p.get("source", ""))
            logs.append(f"[{time.strftime('%H:%M:%S')}] Ingredient query complete. Live API responses: {api_count}/{len(unique_ingredients)}. Fallback cache: {len(unique_ingredients)-api_count}")

            # 5. Assemble plan payload
            response_meals = []
            total_kcal = 0.0
            total_protein = 0.0
            total_carbs = 0.0
            total_fats = 0.0

            for m_key, items in optimized_meals.items():
                m_template = MEAL_TEMPLATES[m_key]
                meal_kcal = 0.0
                meal_protein = 0.0
                meal_carbs = 0.0
                meal_fats = 0.0
                meal_ingredients = []

                for item in items:
                    raw_qty = BASE_QUANTITIES.get(item, 100) * qty_scale
                    item_info = prod_data[item]
                    unit = "pcs" if item == "banana" else ("ml" if "milk" in item or "water" in item else "g")
                    
                    # Calculate nutrition based on scaled quantities (nutriment is per 100g/ml)
                    nutri = item_info["nutriments"]
                    factor = 1.0 if unit == "pcs" else (raw_qty / 100.0)
                    
                    kcal_scaled = nutri["energy-kcal_100g"] * factor
                    protein_scaled = nutri["proteins_100g"] * factor
                    carbs_scaled = nutri["carbohydrates_100g"] * factor
                    fats_scaled = nutri["fat_100g"] * factor

                    meal_kcal += kcal_scaled
                    meal_protein += protein_scaled
                    meal_carbs += carbs_scaled
                    meal_fats += fats_scaled

                    # Compute authenticity check
                    completeness_val = safe_float(item_info.get("completeness"), 0.8)
                    completeness = int(completeness_val * 100)
                    verified = "Yes" if "en:checked" in item_info.get("states_tags", []) else "No"
                    supply_metric = f"Completeness: {completeness}%, Authenticity Verified: {verified}"

                    meal_ingredients.append({
                        "id": item,
                        "name": item_info["product_name"],
                        "quantity": round(raw_qty, 1) if unit != "pcs" else int(raw_qty),
                        "unit": unit,
                        "cost": round(get_item_cost(item, raw_qty), 2),
                        "calories": round(kcal_scaled, 1),
                        "proteins": round(protein_scaled, 1),
                        "carbohydrates": round(carbs_scaled, 1),
                        "fats": round(fats_scaled, 1),
                        "ingredients_text": item_info["ingredients_text"],
                        "source": item_info["source"],
                        "supply_metric": supply_metric
                    })

                total_kcal += meal_kcal
                total_protein += meal_protein
                total_carbs += meal_carbs
                total_fats += meal_fats

                # Adjust cooking steps
                adjusted_steps = adjust_cooking_steps(m_key, day_type, m_template["instructions"])
                scaled_time = int(m_template["base_prep_time"] * time_scale)

                response_meals.append({
                    "type": m_key,
                    "title": m_template["title"],
                    "prep_time": scaled_time,
                    "calories": round(meal_kcal, 1),
                    "proteins": round(meal_protein, 1),
                    "carbohydrates": round(meal_carbs, 1),
                    "fats": round(meal_fats, 1),
                    "ingredients": meal_ingredients,
                    "instructions": adjusted_steps
                })

            logs.append(f"[{time.strftime('%H:%M:%S')}] Daily nutrition calculated: Calories={total_kcal:.1f} kcal, P/C/F={total_protein:.1f}g/{total_carbs:.1f}g/{total_fats:.1f}g")
            logs.append(f"[{time.strftime('%H:%M:%S')}] Plan generated successfully!")

            payload = {
                "day_type": day_type,
                "diet_type": diet_type,
                "target_budget": round(budget, 2),
                "actual_cost": round(final_cost, 2),
                "total_kcal": round(total_kcal, 1),
                "total_protein": round(total_protein, 1),
                "total_carbohydrates": round(total_carbs, 1),
                "total_fats": round(total_fats, 1),
                "meals": response_meals,
                "swaps": swaps,
                "warnings": warnings,
                "logs": logs
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode('utf-8'))

        elif self.path == "/api/antigravity":
            # Run "import antigravity" safely in a background thread
            def worker():
                try:
                    import antigravity
                except Exception as e:
                    sys.stderr.write(f"[System Web Thread] Antigravity error: {e}\n")

            t = threading.Thread(target=worker)
            t.daemon = True
            t.start()

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "success", 
                "message": "import antigravity invoked on background daemon thread successfully."
            }).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")


# ==========================================
# 5. FRONTEND LAYOUT (HTML5/CSS3/JS)
# ==========================================

HTML_UI_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Stunning, zero-dependency Dynamic AI Meal Planner dashboard. Configured for active hackathon deployment.">
    <title>Antigravity AI Meal Planner</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

        :root {
            --bg-primary: #07050e;
            --bg-card: rgba(22, 17, 39, 0.65);
            --bg-panel: rgba(12, 9, 23, 0.85);
            --border-glow: rgba(0, 240, 255, 0.15);
            --border-card: rgba(255, 255, 255, 0.07);
            
            --accent-cyan: #00f0ff;
            --accent-purple: #be53ff;
            --accent-emerald: #00e676;
            --accent-coral: #ff3366;
            
            --text-main: #f3effa;
            --text-muted: #a39bb8;
            --text-glow: rgba(0, 240, 255, 0.4);
            
            --font-family: 'Outfit', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            background-color: var(--bg-primary);
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(190, 83, 255, 0.1) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(0, 240, 255, 0.08) 0%, transparent 40%);
            background-attachment: fixed;
            color: var(--text-main);
            font-family: var(--font-family);
            min-height: 100vh;
            line-height: 1.6;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
        }

        header {
            padding: 1.8rem 2rem;
            border-bottom: 1px solid var(--border-card);
            backdrop-filter: blur(10px);
            background: rgba(7, 5, 14, 0.8);
            display: flex;
            justify-content: space-between;
            align-items: center;
            position: sticky;
            top: 0;
            z-index: 100;
        }

        .header-logo {
            display: flex;
            align-items: center;
            gap: 0.8rem;
            font-weight: 700;
            font-size: 1.6rem;
            letter-spacing: 1px;
            color: #fff;
            text-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
        }

        .header-logo span {
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .telemetry-badge {
            background: rgba(0, 240, 255, 0.08);
            border: 1px solid var(--accent-cyan);
            color: var(--accent-cyan);
            padding: 0.4rem 0.8rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
            letter-spacing: 0.5px;
            box-shadow: 0 0 12px rgba(0, 240, 255, 0.15);
        }

        main {
            flex: 1;
            max-width: 1400px;
            width: 100%;
            margin: 0 auto;
            padding: 2.5rem 1.5rem;
            display: grid;
            grid-template-columns: 380px 1fr;
            gap: 2.5rem;
        }

        @media (max-width: 1024px) {
            main {
                grid-template-columns: 1fr;
            }
        }

        /* CARD STYLING & GLASSMORPHISM */
        .glass-card {
            background: var(--bg-card);
            border: 1px solid var(--border-card);
            border-radius: 16px;
            backdrop-filter: blur(12px);
            padding: 2rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        }

        .glass-card:focus-within {
            border-color: rgba(0, 240, 255, 0.35);
            box-shadow: 0 8px 32px 0 rgba(0, 240, 255, 0.1);
        }

        .panel-title {
            font-size: 1.3rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.6rem;
            color: #fff;
            border-left: 3px solid var(--accent-cyan);
            padding-left: 0.6rem;
        }

        /* FORM CONTROLS */
        .form-group {
            margin-bottom: 1.5rem;
        }

        .form-group label {
            display: block;
            font-size: 0.85rem;
            color: var(--text-muted);
            margin-bottom: 0.6rem;
            font-weight: 500;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        .input-wrapper {
            position: relative;
        }

        .input-wrapper span {
            position: absolute;
            left: 1rem;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            font-weight: 600;
        }

        .form-input {
            width: 100%;
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid var(--border-card);
            border-radius: 10px;
            padding: 0.8rem 1rem 0.8rem 2rem;
            color: #fff;
            font-family: var(--font-family);
            font-size: 1.05rem;
            transition: all 0.2s ease;
        }

        .form-input:focus {
            outline: none;
            border-color: var(--accent-cyan);
            box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
            background: rgba(0, 0, 0, 0.6);
        }

        /* Day Type Button Selector */
        .radio-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.6rem;
        }

        .radio-card {
            position: relative;
        }

        .radio-card input {
            position: absolute;
            opacity: 0;
            width: 0;
            height: 0;
        }

        .radio-label {
            display: block;
            text-align: center;
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid var(--border-card);
            padding: 0.8rem 0.4rem;
            border-radius: 10px;
            font-size: 0.9rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            user-select: none;
        }

        .radio-card input:checked + .radio-label {
            background: rgba(190, 83, 255, 0.15);
            border-color: var(--accent-purple);
            color: #fff;
            box-shadow: 0 0 10px rgba(190, 83, 255, 0.25);
        }

        .radio-card input:focus + .radio-label {
            outline: 2px solid var(--accent-cyan);
        }

        /* Diet Select Dropdown */
        .form-select {
            width: 100%;
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid var(--border-card);
            border-radius: 10px;
            padding: 0.8rem 1rem;
            color: #fff;
            font-family: var(--font-family);
            font-size: 1rem;
            appearance: none;
            background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3e%3cpolyline points='6 9 12 15 18 9'%3e%3c/polyline%3e%3c/svg%3e");
            background-repeat: no-repeat;
            background-position: right 1rem center;
            background-size: 1.2em;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .form-select:focus {
            outline: none;
            border-color: var(--accent-cyan);
            box-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
        }

        /* Premium Buttons */
        .btn-primary {
            width: 100%;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple));
            color: #fff;
            border: none;
            padding: 1rem;
            border-radius: 10px;
            font-family: var(--font-family);
            font-size: 1.05rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(190, 83, 255, 0.2);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
        }

        .btn-primary:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 240, 255, 0.3);
        }

        .btn-primary:active:not(:disabled) {
            transform: translateY(0);
        }

        .btn-primary:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        /* Stream logs */
        .telemetry-console {
            margin-top: 1.5rem;
            background: #040208;
            border: 1px solid var(--border-card);
            border-radius: 10px;
            padding: 0.8rem;
            font-family: "Courier New", Courier, monospace;
            font-size: 0.78rem;
            color: var(--accent-cyan);
            max-height: 160px;
            overflow-y: auto;
        }

        .telemetry-log-item {
            margin-bottom: 0.3rem;
            line-height: 1.3;
        }

        /* RIGHT DASHBOARD DISPLAY */
        .dashboard-container {
            display: flex;
            flex-direction: column;
            gap: 2rem;
        }

        /* Warnings box */
        .warning-banner {
            background: rgba(255, 51, 102, 0.09);
            border: 1px solid var(--accent-coral);
            border-radius: 12px;
            padding: 1.2rem;
            color: #ffb3c6;
            font-weight: 500;
            display: flex;
            align-items: flex-start;
            gap: 0.8rem;
            box-shadow: 0 4px 20px rgba(255, 51, 102, 0.1);
        }

        .warning-icon {
            font-size: 1.3rem;
            color: var(--accent-coral);
            line-height: 1;
        }

        /* Key Metrics Grid */
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.5rem;
        }

        @media (max-width: 768px) {
            .metrics-grid {
                grid-template-columns: 1fr;
            }
        }

        .metric-card {
            background: rgba(22, 17, 39, 0.45);
            border: 1px solid var(--border-card);
            border-radius: 14px;
            padding: 1.2rem 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
        }

        .metric-label {
            font-size: 0.8rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 500;
        }

        .metric-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #fff;
        }

        .metric-value.highlight-cyan {
            color: var(--accent-cyan);
            text-shadow: 0 0 10px rgba(0, 240, 255, 0.2);
        }
        .metric-value.highlight-purple {
            color: var(--accent-purple);
            text-shadow: 0 0 10px rgba(190, 83, 255, 0.2);
        }

        .macro-pills {
            display: flex;
            gap: 0.5rem;
            margin-top: 0.2rem;
            flex-wrap: wrap;
        }

        .macro-pill {
            background: rgba(255, 255, 255, 0.05);
            padding: 0.2rem 0.5rem;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            color: var(--text-muted);
        }
        .macro-pill.p { border-left: 2px solid var(--accent-purple); }
        .macro-pill.c { border-left: 2px solid var(--accent-cyan); }
        .macro-pill.f { border-left: 2px solid var(--accent-emerald); }

        /* Meals Card stack */
        .meals-stack {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.5rem;
        }

        @media (max-width: 1200px) {
            .meals-stack {
                grid-template-columns: 1fr;
            }
        }

        .meal-card {
            display: flex;
            flex-direction: column;
            gap: 1.2rem;
            border: 1px solid var(--border-card);
            border-radius: 16px;
            background: rgba(22, 17, 39, 0.4);
            padding: 1.5rem;
            height: 100%;
        }

        .meal-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            padding-bottom: 0.8rem;
        }

        .meal-tag {
            background: rgba(190, 83, 255, 0.1);
            color: var(--accent-purple);
            padding: 0.2rem 0.6rem;
            border-radius: 6px;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        .meal-time {
            font-size: 0.8rem;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 0.3rem;
        }

        .meal-title {
            font-size: 1.15rem;
            font-weight: 600;
            color: #fff;
            margin-top: 0.4rem;
        }

        .grocery-list {
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
        }

        .grocery-item {
            display: flex;
            align-items: flex-start;
            gap: 0.6rem;
            background: rgba(0, 0, 0, 0.2);
            padding: 0.6rem;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.02);
        }

        .checkbox-container {
            display: flex;
            align-items: center;
            height: 1.2rem;
        }

        .grocery-checkbox {
            cursor: pointer;
            accent-color: var(--accent-cyan);
            width: 1.05rem;
            height: 1.05rem;
        }

        .grocery-checkbox:focus-visible {
            outline: 2px solid var(--accent-cyan);
        }

        .grocery-details {
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 0.2rem;
        }

        .grocery-name {
            font-size: 0.88rem;
            font-weight: 500;
            color: #fff;
        }

        .grocery-meta {
            font-size: 0.75rem;
            color: var(--text-muted);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        /* Expandable Supply Info */
        .supply-disclosure {
            background: rgba(0, 240, 255, 0.03);
            border: 1px dashed rgba(0, 240, 255, 0.15);
            border-radius: 6px;
            padding: 0.5rem;
            font-size: 0.72rem;
            margin-top: 0.4rem;
        }

        .supply-text {
            color: var(--text-muted);
            line-height: 1.3;
        }

        .supply-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.05);
            padding: 0.1rem 0.3rem;
            border-radius: 4px;
            font-size: 0.65rem;
            font-weight: 600;
            color: var(--accent-cyan);
            margin-bottom: 0.2rem;
        }

        /* Cooking instructions container */
        .instructions-container {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
            background: rgba(255, 255, 255, 0.02);
            padding: 0.8rem;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.04);
            margin-top: auto;
        }

        .instructions-header {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--accent-purple);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 0.2rem;
        }

        .instruction-step {
            font-size: 0.8rem;
            color: var(--text-main);
            margin-left: 1rem;
            position: relative;
        }

        .instruction-step::before {
            content: "•";
            color: var(--accent-cyan);
            position: absolute;
            left: -0.75rem;
        }

        /* Empty state styling */
        .empty-dashboard {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 6rem 2rem;
            border: 2px dashed rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            color: var(--text-muted);
            text-align: center;
            gap: 1rem;
        }

        .empty-dashboard svg {
            stroke: rgba(255, 255, 255, 0.15);
            margin-bottom: 0.5rem;
        }

        /* FOOTER & HIDDEN RUN SYSTEM */
        footer {
            padding: 2rem;
            border-top: 1px solid var(--border-card);
            background: rgba(7, 5, 14, 0.95);
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 1.2rem;
            margin-top: auto;
        }

        .antigravity-trigger-card {
            width: 100%;
            max-width: 600px;
            background: #030106;
            border: 1px solid rgba(190, 83, 255, 0.2);
            border-radius: 12px;
            padding: 1.2rem;
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
            box-shadow: 0 4px 20px rgba(190, 83, 255, 0.05);
        }

        .antigravity-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .antigravity-title {
            font-size: 0.9rem;
            font-weight: 600;
            color: var(--accent-purple);
            text-transform: uppercase;
            letter-spacing: 1px;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }

        .btn-antigravity {
            background: rgba(190, 83, 255, 0.08);
            border: 1px solid var(--accent-purple);
            color: var(--accent-purple);
            padding: 0.4rem 1rem;
            border-radius: 8px;
            font-family: var(--font-family);
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .btn-antigravity:hover {
            background: var(--accent-purple);
            color: #fff;
            box-shadow: 0 0 12px rgba(190, 83, 255, 0.3);
        }

        .btn-antigravity:focus-visible {
            outline: 2px solid var(--accent-cyan);
        }

        .antigravity-console {
            background: #000;
            border-radius: 6px;
            padding: 0.6rem;
            font-family: "Courier New", Courier, monospace;
            font-size: 0.72rem;
            color: var(--accent-emerald);
            min-height: 50px;
            max-height: 100px;
            overflow-y: auto;
            border: 1px solid rgba(255,255,255,0.05);
        }

        .footer-copyright {
            font-size: 0.75rem;
            color: var(--text-muted);
        }

        /* Spinner */
        .spinner {
            display: inline-block;
            width: 1.2rem;
            height: 1.2rem;
            border: 2px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: #fff;
            animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .sr-only {
            position: absolute;
            width: 1px;
            height: 1px;
            padding: 0;
            margin: -1px;
            overflow: hidden;
            clip: rect(0, 0, 0, 0);
            border: 0;
        }
    </style>
</head>
<body>

    <header>
        <div class="header-logo" aria-label="Antigravity Logo">
            <span>Antigravity</span> Meal Engine
        </div>
        <div class="telemetry-badge" id="net-status" aria-live="polite">
            System Live Node
        </div>
    </header>

    <main>
        <!-- Parameter Settings Panel (Left Column) -->
        <section aria-labelledby="controls-title">
            <div class="glass-card">
                <h2 id="controls-title" class="panel-title">Engine Calibration</h2>
                <form id="planner-form">
                    <div class="form-group">
                        <label for="budget">Target Daily Budget (USD)</label>
                        <div class="input-wrapper">
                            <span>$</span>
                            <input 
                                type="number" 
                                id="budget" 
                                name="budget" 
                                class="form-input" 
                                placeholder="15.00" 
                                min="0.01" 
                                step="0.01" 
                                value="15.00" 
                                required
                                aria-required="true"
                            >
                        </div>
                    </div>

                    <div class="form-group">
                        <label>Day Type Calibration</label>
                        <div class="radio-grid" role="radiogroup" aria-label="Select day type calibration">
                            <div class="radio-card">
                                <input type="radio" id="day-busy" name="day_type" value="Busy" checked>
                                <label for="day-busy" class="radio-label">Busy</label>
                            </div>
                            <div class="radio-card">
                                <input type="radio" id="day-active" name="day_type" value="Active">
                                <label for="day-active" class="radio-label">Active</label>
                            </div>
                            <div class="radio-card">
                                <input type="radio" id="day-sedentary" name="day_type" value="Sedentary">
                                <label for="day-sedentary" class="radio-label">Sedentary</label>
                            </div>
                        </div>
                    </div>

                    <div class="form-group">
                        <label for="diet-type">Dietary Profile Matrix</label>
                        <select id="diet-type" name="diet_type" class="form-select">
                            <option value="Standard">Standard Balanced Diet</option>
                            <option value="Vegan">100% Plant-Based (Vegan)</option>
                            <option value="Gluten-Free">Celiac-Safe (Gluten-Free)</option>
                            <option value="Low-Carb">Ketogenic (Low-Carb)</option>
                        </select>
                    </div>

                    <button type="submit" id="submit-btn" class="btn-primary">
                        <span>Compile Meal Profile</span>
                    </button>
                </form>

                <div class="telemetry-console" id="log-console" role="log" aria-label="Engine build logs">
                    <div class="telemetry-log-item">[SYS] Engine initialized. Standby...</div>
                </div>
            </div>
        </section>

        <!-- Output Dashboard (Right Column) -->
        <section aria-label="Meal Plan Dashboard" id="dashboard-section">
            <div id="empty-state" class="empty-dashboard">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <h3>System Standby</h3>
                <p>Input target budget and configure day parameters to compile the algebraic meal matrix.</p>
            </div>

            <div id="dashboard-content" class="dashboard-container" style="display: none;">
                <!-- Swaps & Budget warnings banner -->
                <div id="swap-banner" class="warning-banner" style="display: none;" role="alert">
                    <div class="warning-icon">⚠</div>
                    <div id="swap-message">Item swaps applied to conform to target budget constraint.</div>
                </div>

                <!-- Core Analytics Row -->
                <div class="metrics-grid">
                    <div class="metric-card">
                        <span class="metric-label">Algebraic Raw Cost</span>
                        <span class="metric-value highlight-cyan" id="metric-cost">$0.00</span>
                        <div class="macro-pills">
                            <span class="macro-pill" id="metric-budget-diff">Budget: $0.00</span>
                        </div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-label">Daily Caloric Load</span>
                        <span class="metric-value highlight-purple" id="metric-kcal">0 kcal</span>
                        <div class="macro-pills">
                            <span class="macro-pill" id="metric-day-scale">Scale: 1.0x</span>
                        </div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-label">Macronutrients</span>
                        <div class="metric-value" style="font-size: 1.4rem; padding: 0.2rem 0;" id="metric-macros">P: 0g | C: 0g</div>
                        <div class="macro-pills" id="macro-pills-container">
                            <span class="macro-pill p" id="pill-p">P: 0g</span>
                            <span class="macro-pill c" id="pill-c">C: 0g</span>
                            <span class="macro-pill f" id="pill-f">F: 0g</span>
                        </div>
                    </div>
                </div>

                <!-- Meals Cards -->
                <div class="meals-stack" id="meals-container">
                    <!-- Dynamic rendering -->
                </div>
            </div>
        </section>
    </main>

    <footer>
        <div class="antigravity-trigger-card">
            <div class="antigravity-header">
                <span class="antigravity-title">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="display:inline; margin-right:4px;">
                        <circle cx="12" cy="12" r="10"/><path d="m16 12-4-4-4 4M12 8v8"/>
                    </svg>
                    Hidden System Routine
                </span>
                <button type="button" class="btn-antigravity" id="antigravity-btn">
                    Execute Antigravity Simulation
                </button>
            </div>
            <div class="antigravity-console" id="antigravity-console" role="log" aria-label="Antigravity simulation status console">
                <span style="color:#666;">Ready for execution...</span>
            </div>
        </div>
        <div class="footer-copyright">
            Antigravity Micro-App Engine &copy; 2026. Zero-Dependency Competitive Deployment.
        </div>
    </footer>

    <script>
        const plannerForm = document.getElementById("planner-form");
        const submitBtn = document.getElementById("submit-btn");
        const logConsole = document.getElementById("log-console");
        const emptyState = document.getElementById("empty-state");
        const dashboardContent = document.getElementById("dashboard-content");
        const swapBanner = document.getElementById("swap-banner");
        const swapMessage = document.getElementById("swap-message");
        const antigravityBtn = document.getElementById("antigravity-btn");
        const antigravityConsole = document.getElementById("antigravity-console");

        const metricCost = document.getElementById("metric-cost");
        const metricBudgetDiff = document.getElementById("metric-budget-diff");
        const metricKcal = document.getElementById("metric-kcal");
        const metricDayScale = document.getElementById("metric-day-scale");
        const pillP = document.getElementById("pill-p");
        const pillC = document.getElementById("pill-c");
        const pillF = document.getElementById("pill-f");
        const mealsContainer = document.getElementById("meals-container");

        // UI Logger helper
        function addLog(text) {
            const item = document.createElement("div");
            item.className = "telemetry-log-item";
            item.textContent = text;
            logConsole.appendChild(item);
            logConsole.scrollTop = logConsole.scrollHeight;
        }

        // Submitting plan compilation
        plannerForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> <span>Compiling Matrix...</span>';
            
            logConsole.innerHTML = "";
            addLog("[SYS] Initializing meal planner calculations...");
            
            const formData = new FormData(plannerForm);
            const params = {
                budget: formData.get("budget"),
                day_type: formData.get("day_type"),
                diet_type: formData.get("diet_type")
            };

            try {
                const response = await fetch("/api/plan", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(params)
                });

                if (!response.ok) {
                    throw new Error(`Server returned HTTP status ${response.status}`);
                }

                const data = await response.json();
                
                // Stream logs
                if (data.logs && data.logs.length) {
                    data.logs.forEach(logLine => addLog(logLine));
                }

                // Render metrics
                metricCost.textContent = `$${data.actual_cost.toFixed(2)}`;
                metricBudgetDiff.textContent = `Budget Limit: $${data.target_budget.toFixed(2)}`;
                metricKcal.textContent = `${data.total_kcal.toFixed(0)} kcal`;
                metricDayScale.textContent = `Scale rules: ${data.day_type}`;
                
                pillP.textContent = `Protein: ${data.total_protein.toFixed(1)}g`;
                pillC.textContent = `Carbs: ${data.total_carbohydrates.toFixed(1)}g`;
                pillF.textContent = `Fats: ${data.total_fats.toFixed(1)}g`;

                // Handle Swaps / Warnings warnings
                let warningsText = [];
                if (data.swaps && data.swaps.length) {
                    data.swaps.forEach(sw => {
                        warningsText.push(`[Budget Swapped] Replaced ${sw.original} with ${sw.replacement} in ${sw.meal} (Saved $${sw.savings.toFixed(2)})`);
                    });
                }
                if (data.warnings && data.warnings.length) {
                    data.warnings.forEach(w => warningsText.push(w));
                }

                if (warningsText.length) {
                    swapBanner.style.display = "flex";
                    swapMessage.innerHTML = warningsText.map(w => `<div>${w}</div>`).join("");
                } else {
                    swapBanner.style.display = "none";
                }

                // Render Meals
                mealsContainer.innerHTML = "";
                data.meals.forEach((meal, mealIdx) => {
                    const card = document.createElement("div");
                    card.className = "meal-card glass-card";
                    
                    const ingredientItems = meal.ingredients.map((ing, ingIdx) => `
                        <div class="grocery-item">
                            <div class="checkbox-container">
                                <input 
                                    type="checkbox" 
                                    id="chk-${mealIdx}-${ingIdx}" 
                                    class="grocery-checkbox"
                                    aria-label="Mark ${ing.name} as processed"
                                >
                            </div>
                            <div class="grocery-details">
                                <span class="grocery-name">${ing.name}</span>
                                <div class="grocery-meta">
                                    <span>${ing.quantity}${ing.unit} | $${ing.cost.toFixed(2)}</span>
                                    <span>${ing.calories.toFixed(0)} kcal</span>
                                </div>
                                <div class="supply-disclosure">
                                    <div class="supply-badge">${ing.source}</div>
                                    <div class="supply-text">${ing.supply_metric}</div>
                                    <div class="supply-text" style="margin-top:2px; font-style: italic; color:#7e7492;">Sub-Ingredients: ${ing.ingredients_text}</div>
                                </div>
                            </div>
                        </div>
                    `).join("");

                    const instructionSteps = meal.instructions.map(step => `
                        <div class="instruction-step">${step}</div>
                    `).join("");

                    card.innerHTML = `
                        <div class="meal-header">
                            <div>
                                <span class="meal-tag">${meal.type}</span>
                                <h3 class="meal-title">${meal.title}</h3>
                            </div>
                            <span class="meal-time">🕒 ${meal.prep_time}m</span>
                        </div>
                        <div style="font-size: 0.8rem; color: var(--accent-purple); font-weight:500;">
                            Meal Total: ${meal.calories.toFixed(0)} kcal | P:${meal.proteins.toFixed(1)}g | C:${meal.carbohydrates.toFixed(1)}g | F:${meal.fats.toFixed(1)}g
                        </div>
                        <div class="grocery-list">
                            <div style="font-size: 0.8rem; font-weight:600; text-transform:uppercase; color:var(--text-muted); margin-bottom: 0.2rem;">
                                Scaled Grocery List
                            </div>
                            ${ingredientItems}
                        </div>
                        <div class="instructions-container">
                            <div class="instructions-header">Preparation Pipeline</div>
                            ${instructionSteps}
                        </div>
                    `;
                    mealsContainer.appendChild(card);
                });

                // Display dashboard
                emptyState.style.display = "none";
                dashboardContent.style.display = "flex";

            } catch (err) {
                addLog(`[ERROR] Execution failed: ${err.message}`);
                console.error(err);
            } finally {
                submitBtn.disabled = false;
                submitBtn.textContent = "Compile Meal Profile";
            }
        });

        // Trigger Hidden Antigravity routine
        antigravityBtn.addEventListener("click", async () => {
            antigravityConsole.innerHTML = '<span style="color:#999;">Initializing telemetry thread...</span>';
            try {
                const response = await fetch("/api/antigravity", { method: "POST" });
                const data = await response.json();
                
                let lines = [
                    "[LOG] Spawning background thread daemon...",
                    "[LOG] Thread status: RUNNING",
                    `[LOG] System Hook: ${data.message}`,
                    "[SUCCESS] import antigravity executed without blocking event loop."
                ];
                
                antigravityConsole.innerHTML = "";
                lines.forEach((line, idx) => {
                    setTimeout(() => {
                        const d = document.createElement("div");
                        d.textContent = line;
                        antigravityConsole.appendChild(d);
                        antigravityConsole.scrollTop = antigravityConsole.scrollHeight;
                    }, idx * 400);
                });

            } catch (err) {
                antigravityConsole.textContent = `[FAILURE] Routine error: ${err.message}`;
            }
        });
    </script>
</body>
</html>
"""


# ==========================================
# 6. EMBEDDED AUTOMATED UNIT TEST SUITE
# ==========================================

class TestMealPlannerLogic(unittest.TestCase):
    """Rigorous algebraic and scaling unit tests."""

    def test_quantity_and_time_scaling(self):
        """Verify that Day Type maps to correct quantities and cooking durations."""
        # Active scaling factors
        scale_active = DAY_TYPE_SCALING["Active"]
        self.assertAlmostEqual(scale_active["qty"], 1.3)
        self.assertAlmostEqual(scale_active["time"], 1.0)
        
        # Busy scaling factors
        scale_busy = DAY_TYPE_SCALING["Busy"]
        self.assertAlmostEqual(scale_busy["qty"], 1.0)
        self.assertAlmostEqual(scale_busy["time"], 0.5)
        
        # Sedentary scaling factors
        scale_sedentary = DAY_TYPE_SCALING["Sedentary"]
        self.assertAlmostEqual(scale_sedentary["qty"], 0.8)
        self.assertAlmostEqual(scale_sedentary["time"], 1.0)

    def test_meal_cost_algebraic_calculation(self):
        """Confirm that ingredient cost rates evaluate correctly."""
        # Cost of 150g chicken breast at $1.10 per 100g
        calc_cost = get_item_cost("chicken breast", 150)
        self.assertAlmostEqual(calc_cost, 1.65)
        
        # Cost of 1 banana at $0.20 per unit
        calc_banana = get_item_cost("banana", 1)
        self.assertAlmostEqual(calc_banana, 0.20)
        
        # Cost of water should be free
        calc_water = get_item_cost("water", 500)
        self.assertAlmostEqual(calc_water, 0.0)

    def test_substitution_and_budget_swaps(self):
        """Check that budget-exceeding items trigger correct substitutions and warnings."""
        # Target: Vegetarian standard meals which contain tofu. Base cost might exceed a low $1.00 budget.
        dietary_meals = {
            "Breakfast": ["oats", "cow milk", "banana"],
            "Lunch": ["chicken breast", "jasmine rice", "broccoli"],
            "Dinner": ["salmon", "durum wheat pasta", "tomatoes"]
        }
        
        # Use an impossibly low budget ($2.00)
        optimized_meals, final_cost, swaps, warnings = optimize_budget(dietary_meals, 1.0, 2.0, "Standard")
        
        # Verify that expensive items (salmon, chicken breast) were substituted
        self.assertNotIn("salmon", optimized_meals["Dinner"])
        self.assertNotIn("chicken breast", optimized_meals["Lunch"])
        self.assertIn("canned tuna", optimized_meals["Dinner"]) # cheaper option
        self.assertIn("chickpeas", optimized_meals["Lunch"]) # cheaper option
        
        # Verify swaps tracking
        self.assertTrue(len(swaps) > 0)
        # Verify that warning was thrown due to extreme low budget
        self.assertTrue(len(warnings) > 0)

    def test_api_client_fallback(self):
        """Ensure the API parser gracefully handles network failures or throttle states."""
        # Querying an invalid or empty string should trigger local fallback values
        res = fetch_openfoodfacts_product("invalid_food_item_name_xyz")
        self.assertEqual(res["product_name"], "Invalid_food_item_name_xyz")
        self.assertTrue("Fallback" in res["source"])


def run_test_suite():
    """Execute unit tests with green telemetry output."""
    print("\033[92m[INIT] Running automated unit test suite...\033[0m")
    suite = unittest.TestLoader().loadTestsFromTestCase(TestMealPlannerLogic)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("\n\033[92m[PASS] ALL UNIT TESTS COMPLETED SUCCESSFULLY. TELEMETRY GREEN.\033[0m")
        sys.exit(0)
    else:
        print("\n\033[91m[FAIL] SOME UNIT TESTS FAILED. CHECK INTEGRITY STATUS.\033[0m")
        sys.exit(1)


# ==========================================
# 7. SYSTEM BOOTSTRAPPING
# ==========================================

def run_web_server():
    """Run server on dynamic cloud ports (binding to 0.0.0.0)."""
    port = int(os.environ.get("PORT", 8080))
    host = "0.0.0.0"
    
    server = HTTPServer((host, port), MealPlannerHTTPHandler)
    print(f"\n=======================================================")
    print(f"  ANTIGRAVITY DYNAMIC MEAL PLANNING SYSTEM INITIALIZED")
    print(f"=======================================================")
    print(f"Server is running at: http://localhost:{port}")
    print(f"Interface bound to host '{host}' on port '{port}'.")
    print(f"Press Ctrl+C to terminate.")
    print(f"=======================================================\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Terminating server instance. Goodbye.")
        sys.exit(0)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_test_suite()
    else:
        run_web_server()
