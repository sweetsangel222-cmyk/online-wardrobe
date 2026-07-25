import streamlit as st
import pandas as pd
import datetime
from PIL import Image
import os

import json

# Setup permanent storage file
DB_FILE = "wardrobe_db.json"

def load_wardrobe():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_wardrobe(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Initialize App Settings & Directories
st.set_page_config(page_title="Online Wardrobe", page_icon="👗", layout="wide")
IMAGE_DIR = "wardrobe_images"
OOTD_DIR = "ootd_images"
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(OOTD_DIR, exist_ok=True)

# Initialize Session State Data if it doesn't exist
if 'wardrobe' not in st.session_state:
    st.session_state.wardrobe = load_wardrobe()
if 'ootd_history' not in st.session_state:
    st.session_state.ootd_history = []

# App Header
st.title("👗 Online Wardrobe")
st.write("Welcome, Dhruvi! Manage your clothes, track your styles, and let AI plan your outfits.")
st.markdown("---")

# Sidebar Navigation
menu = ["Add Item", "My Wardrobe", "AI Stylist & Suggestions", "Manual Outfit Builder", "OOTD Camera Section"]
choice = st.sidebar.selectbox("Navigate", menu)

# --- 1. ADD ITEM ---
if choice == "Add Item":
    st.header("➕ Add New Item to Your Wardrobe")
    
    uploaded_file = st.file_uploader("Upload a photo of the item", type=["jpg", "jpeg", "png"])
    name = st.text_input("Item Name (e.g., White T-Shirt, Floral Kurti)")
    category = st.selectbox("Category", ["Jeans", "Shorts", "T-shirt", "Shirt", "Kurti", "Frocks", "Accessories", "Bags", "Shoes", "Watches"])
    
    col1, col2 = st.columns(2)
    with col1:
        is_pressed = st.checkbox("Is it Pressed / Ironed?")
    with col2:
        is_favorite = st.checkbox("Mark as Favorite ❤️")
        
    if st.button("Save to Wardrobe"):
        if uploaded_file and name:
            # Save Image Locally
            img_path = os.path.join(IMAGE_DIR, f"{name.replace(' ', '_')}_{category}.png")
            image = Image.open(uploaded_file)
            image.save(img_path)
            
            # Save Item Data
            item_data = {
                "id": len(st.session_state.wardrobe) + 1,
                "name": name,
                "category": category,
                "pressed": is_pressed,
                "favorite": is_favorite,
                "image_path": img_path,
                "worn_this_week": 0
            }
            st.session_state.wardrobe.append(item_data)
            save_wardrobe(st.session_state.wardrobe)
            st.success(f"Successfully added {name} to your Online Wardrobe!")
        else:
            st.error("Please provide both a name and a photo.")

# --- 2. MY WARDROBE ---
elif choice == "My Wardrobe":
    st.header("🛍️ Your Digital Closet")
    
    if not st.session_state.wardrobe:
        st.info("Your wardrobe is currently empty. Go to 'Add Item' to start building it!")
    else:
        # Filter options
        filter_cat = st.selectbox("Filter by Category", ["All"] + ["Jeans", "Shorts", "T-shirt", "Shirt", "Kurti", "Frocks", "Accessories", "Bags", "Shoes", "Watches"])
        fav_only = st.checkbox("Show Favorites ❤️ Only")
        
        # Grid display
        cols = st.columns(4)
        for idx, item in enumerate(st.session_state.wardrobe):
            if filter_cat != "All" and item["category"] != filter_cat:
                continue
            if fav_only and not item["favorite"]:
                continue
                
            with cols[idx % 4]:
                st.image(item["image_path"], caption=item["name"], use_column_width=True)
                st.write(f"**Category:** {item['category']}")
                st.write(f"**Condition:** {'🧼 Pressed' if item['pressed'] else '🧺 Unpressed'}")
                st.write(f"**Worn this week:** {item['worn_this_week']}/2 times")
                if item["favorite"]:
                    st.write("❤️ Favorite")
                
                # Delete/Remove button
                if st.button(f"Delete {item['name']}", key=f"del_{item['id']}_{idx}"):
                    st.session_state.wardrobe.pop(idx)
                    save_wardrobe(st.session_state.wardrobe)
                    st.rerun()

# --- 3. AI STYLIST & SUGGESTIONS ---
elif choice == "AI Stylist & Suggestions":
    st.header("🤖 AI Smart Stylist")
    
    weather = st.selectbox("What's the weather like today?", ["Sunny & Hot", "Rainy/Monsoon", "Cold/Windy", "Pleasant/Cloudy"])
    event = st.text_input("Where are you going today? (e.g., Uncle's wedding, College, Mall hangouts)")
    theme = st.text_input("Is there a specific color theme or dress code? (e.g., Traditional, Yellow, Casual)")
    
    if st.button("Get AI Suggestion"):
        st.subheader("✨ AI Recommendations For You:")
        
        # Filter valid clothes (Must be pressed, and worn less than 2 times this week)
        valid_clothes = [i for i in st.session_state.wardrobe if i["pressed"] and i["worn_this_week"] < 2]
        
        if not valid_clothes:
            st.warning("AI Hint: You don't have enough pressed clothes or some items hit the 2-wear limit! Please check your laundry tags.")
        else:
            st.write(f"Based on the **{weather}** weather and your event **({event})**, here is your optimal look:")
            
            for item in valid_clothes:
                if "wedding" in event.lower() or "traditional" in theme.lower():
                    if item["category"] in ["Kurti", "Frocks", "Accessories", "Bags", "Shoes"]:
                        st.image(item["image_path"], width=150)
                        st.write(f"👉 **{item['name']}** ({item['category']}) - Perfect for the wedding theme!")
                else:
                    if item["category"] in ["Jeans", "T-shirt", "Shirt", "Shorts", "Shoes", "Watches"]:
                        st.image(item["image_path"], width=150)
                        st.write(f"👉 **{item['name']}** ({item['category']}) - Great casual option for this weather.")

# --- 4. MANUAL OUTFIT BUILDER ---
elif choice == "Manual Outfit Builder":
    st.header("🎨 Build Your Own Outfit")
    st.write("Don't like the AI's suggestions today? Mix and match your look yourself!")
    
    if not st.session_state.wardrobe:
        st.info("No clothes available to select.")
    else:
        item_names = [item["name"] for item in st.session_state.wardrobe]
        selected_items = st.multiselect("Pick the pieces you want to wear today:", item_names)
        
        if st.button("Confirm This Outfit & Log Wear Count"):
            for item in st.session_state.wardrobe:
                if item["name"] in selected_items:
                    if item["worn_this_week"] >= 2:
                        st.error(f"⚠️ {item['name']} has already been worn twice this week! Pick something else.")
                    else:
                        item["worn_this_week"] += 1
                        st.success(f"Logged! {item['name']} wear count updated to {item['worn_this_week']}/2.")

# --- 5. OOTD CAMERA SECTION ---
elif choice == "OOTD Camera Section":
    st.header("📸 Ready to Go! Camera Section")
    st.write("All dressed up? Upload your final look below to log your daily outfit history!")
    
    ready_photo = st.file_uploader("Upload your selfie or OOTD photo", type=["jpg", "png", "jpeg"])
    
    if st.button("Log Today's Look"):
        if ready_photo:
            today_str = datetime.date.today().strftime("%Y-%m-%d")
            ootd_path = os.path.join(OOTD_DIR, f"OOTD_{today_str}.png")
            img = Image.open(ready_photo)
            img.save(ootd_path)
            st.session_state.ootd_history.append(ootd_path)
            st.success("Looking great! Your outfit history has been updated.")
        else:
            st.error("Please upload or snap a photo first.")
            
    if st.session_state.ootd_history:
        st.markdown("---")
        st.subheader("📅 Your Past Looks Log")
        cols = st.columns(4)
        for idx, path in enumerate(st.session_state.ootd_history):
            with cols[idx % 4]:
                st.image(path, use_column_width=True)