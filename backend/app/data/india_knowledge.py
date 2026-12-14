"""Curated All-India coordinates, attractions, hotels, and restaurants.

Used to:
1. Provide instant India city autocomplete & coordinate resolution fallback.
2. Enrich or supplement live OpenStreetMap Overpass discoveries when OSM tags
   lack INR entry fees, indoor flags, or dietary metadata (Veg / Non-Veg / Jain).
"""

from typing import Dict, List, Any

INDIA_CITIES: List[Dict[str, Any]] = [
    {"name": "New Delhi", "state": "Delhi", "lat": 28.6139, "lon": 77.2090, "region_type": "metro", "tags": ["Heritage", "Food", "Shopping", "Spirituality"]},
    {"name": "Mumbai", "state": "Maharashtra", "lat": 19.0760, "lon": 72.8777, "region_type": "metro", "tags": ["Heritage", "Beaches", "Food", "Shopping"]},
    {"name": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lon": 77.5946, "region_type": "metro", "tags": ["Nature", "Food", "Shopping"]},
    {"name": "Hyderabad", "state": "Telangana", "lat": 17.3850, "lon": 78.4867, "region_type": "metro", "tags": ["Heritage", "Food", "Shopping"]},
    {"name": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lon": 80.2707, "region_type": "metro", "tags": ["Heritage", "Beaches", "Spirituality", "Food"]},
    {"name": "Kolkata", "state": "West Bengal", "lat": 22.5726, "lon": 88.3639, "region_type": "metro", "tags": ["Heritage", "Food", "Spirituality", "Shopping"]},
    {"name": "Jaipur", "state": "Rajasthan", "lat": 26.9124, "lon": 75.7873, "region_type": "heritage", "tags": ["Heritage", "Shopping", "Food"]},
    {"name": "Udaipur", "state": "Rajasthan", "lat": 24.5854, "lon": 73.7125, "region_type": "heritage", "tags": ["Heritage", "Nature", "Food"]},
    {"name": "Jodhpur", "state": "Rajasthan", "lat": 26.2389, "lon": 73.0243, "region_type": "heritage", "tags": ["Heritage", "Shopping", "Food"]},
    {"name": "Jaisalmer", "state": "Rajasthan", "lat": 26.9157, "lon": 70.9083, "region_type": "heritage", "tags": ["Heritage", "Adventure"]},
    {"name": "Agra", "state": "Uttar Pradesh", "lat": 27.1767, "lon": 78.0081, "region_type": "heritage", "tags": ["Heritage", "Food", "Shopping"]},
    {"name": "Varanasi", "state": "Uttar Pradesh", "lat": 25.3176, "lon": 82.9739, "region_type": "pilgrimage", "tags": ["Spirituality", "Heritage", "Food"]},
    {"name": "Rishikesh", "state": "Uttarakhand", "lat": 30.0869, "lon": 78.2676, "region_type": "pilgrimage", "tags": ["Spirituality", "Adventure", "Nature"]},
    {"name": "Haridwar", "state": "Uttarakhand", "lat": 29.9457, "lon": 78.1642, "region_type": "pilgrimage", "tags": ["Spirituality", "Food"]},
    {"name": "Nainital", "state": "Uttarakhand", "lat": 29.3919, "lon": 79.4542, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Shimla", "state": "Himachal Pradesh", "lat": 31.1048, "lon": 77.1734, "region_type": "hill_station", "tags": ["Nature", "Heritage", "Shopping"]},
    {"name": "Manali", "state": "Himachal Pradesh", "lat": 32.2432, "lon": 77.1892, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Dharamshala", "state": "Himachal Pradesh", "lat": 32.2190, "lon": 76.3234, "region_type": "hill_station", "tags": ["Spirituality", "Nature", "Adventure"]},
    {"name": "Leh", "state": "Ladakh", "lat": 34.1526, "lon": 77.5771, "region_type": "hill_station", "tags": ["Adventure", "Nature", "Spirituality"]},
    {"name": "Srinagar", "state": "Jammu & Kashmir", "lat": 34.0837, "lon": 74.7973, "region_type": "hill_station", "tags": ["Nature", "Heritage", "Shopping"]},
    {"name": "Amritsar", "state": "Punjab", "lat": 31.6340, "lon": 74.8723, "region_type": "pilgrimage", "tags": ["Spirituality", "Heritage", "Food"]},
    {"name": "Goa", "state": "Goa", "lat": 15.4909, "lon": 73.8278, "region_type": "beach", "tags": ["Beaches", "Food", "Adventure", "Heritage"]},
    {"name": "Panaji", "state": "Goa", "lat": 15.4989, "lon": 73.8278, "region_type": "beach", "tags": ["Beaches", "Heritage", "Food"]},
    {"name": "Kochi", "state": "Kerala", "lat": 9.9312, "lon": 76.2673, "region_type": "coastal", "tags": ["Heritage", "Food", "Beaches"]},
    {"name": "Munnar", "state": "Kerala", "lat": 10.0889, "lon": 77.0595, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Alleppey", "state": "Kerala", "lat": 9.4981, "lon": 76.3388, "region_type": "coastal", "tags": ["Nature", "Beaches", "Food"]},
    {"name": "Mysuru", "state": "Karnataka", "lat": 12.2958, "lon": 76.6394, "region_type": "heritage", "tags": ["Heritage", "Nature", "Shopping"]},
    {"name": "Coorg", "state": "Karnataka", "lat": 12.3375, "lon": 75.8069, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Hampi", "state": "Karnataka", "lat": 15.3350, "lon": 76.4600, "region_type": "heritage", "tags": ["Heritage", "Adventure", "Spirituality"]},
    {"name": "Gokarna", "state": "Karnataka", "lat": 14.5479, "lon": 74.3188, "region_type": "beach", "tags": ["Beaches", "Spirituality", "Adventure"]},
    {"name": "Ooty", "state": "Tamil Nadu", "lat": 11.4102, "lon": 76.6950, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Kodaikanal", "state": "Tamil Nadu", "lat": 10.2381, "lon": 77.4892, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Pondicherry", "state": "Puducherry", "lat": 11.9416, "lon": 79.8083, "region_type": "beach", "tags": ["Beaches", "Heritage", "Food", "Spirituality"]},
    {"name": "Madurai", "state": "Tamil Nadu", "lat": 9.9252, "lon": 78.1198, "region_type": "pilgrimage", "tags": ["Spirituality", "Heritage", "Food"]},
    {"name": "Rameswaram", "state": "Tamil Nadu", "lat": 9.2876, "lon": 79.3129, "region_type": "pilgrimage", "tags": ["Spirituality", "Beaches"]},
    {"name": "Kanyakumari", "state": "Tamil Nadu", "lat": 8.0883, "lon": 77.5385, "region_type": "beach", "tags": ["Beaches", "Spirituality", "Nature"]},
    {"name": "Tirupati", "state": "Andhra Pradesh", "lat": 13.6288, "lon": 79.4192, "region_type": "pilgrimage", "tags": ["Spirituality", "Nature"]},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "lat": 17.6868, "lon": 83.2185, "region_type": "coastal", "tags": ["Beaches", "Nature", "Food"]},
    {"name": "Vijayawada", "state": "Andhra Pradesh", "lat": 16.5062, "lon": 80.6480, "region_type": "metro", "tags": ["Spirituality", "Heritage", "Food"]},
    {"name": "Puri", "state": "Odisha", "lat": 19.8135, "lon": 85.8312, "region_type": "pilgrimage", "tags": ["Spirituality", "Beaches", "Heritage"]},
    {"name": "Bhubaneswar", "state": "Odisha", "lat": 20.2961, "lon": 85.8245, "region_type": "heritage", "tags": ["Spirituality", "Heritage", "Food"]},
    {"name": "Darjeeling", "state": "West Bengal", "lat": 27.0410, "lon": 88.2663, "region_type": "hill_station", "tags": ["Nature", "Adventure", "Shopping"]},
    {"name": "Gangtok", "state": "Sikkim", "lat": 27.3314, "lon": 88.6138, "region_type": "hill_station", "tags": ["Nature", "Spirituality", "Adventure"]},
    {"name": "Shillong", "state": "Meghalaya", "lat": 25.5788, "lon": 91.8933, "region_type": "hill_station", "tags": ["Nature", "Adventure", "Food"]},
    {"name": "Guwahati", "state": "Assam", "lat": 26.1445, "lon": 91.7362, "region_type": "metro", "tags": ["Spirituality", "Nature"]},
    {"name": "Tawang", "state": "Arunachal Pradesh", "lat": 27.5861, "lon": 91.8594, "region_type": "hill_station", "tags": ["Spirituality", "Nature", "Adventure"]},
    {"name": "Port Blair", "state": "Andaman & Nicobar Islands", "lat": 11.6234, "lon": 92.7265, "region_type": "beach", "tags": ["Beaches", "Adventure", "Heritage"]},
    {"name": "Ahmedabad", "state": "Gujarat", "lat": 23.0225, "lon": 72.5714, "region_type": "metro", "tags": ["Heritage", "Food", "Shopping"]},
    {"name": "Dwarka", "state": "Gujarat", "lat": 22.2442, "lon": 68.9685, "region_type": "pilgrimage", "tags": ["Spirituality", "Beaches"]},
    {"name": "Bhuj", "state": "Gujarat", "lat": 23.2420, "lon": 69.6669, "region_type": "heritage", "tags": ["Heritage", "Nature", "Shopping"]},
    {"name": "Pune", "state": "Maharashtra", "lat": 18.5204, "lon": 73.8567, "region_type": "metro", "tags": ["Heritage", "Food", "Nature"]},
    {"name": "Lonavala", "state": "Maharashtra", "lat": 18.7557, "lon": 73.4091, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Aurangabad", "state": "Maharashtra", "lat": 19.8762, "lon": 75.3433, "region_type": "heritage", "tags": ["Heritage", "Spirituality"]},
    {"name": "Khajuraho", "state": "Madhya Pradesh", "lat": 24.8318, "lon": 79.9199, "region_type": "heritage", "tags": ["Heritage", "Spirituality"]},
    {"name": "Bhopal", "state": "Madhya Pradesh", "lat": 23.2599, "lon": 77.4126, "region_type": "metro", "tags": ["Heritage", "Nature", "Food"]},
    {"name": "Indore", "state": "Madhya Pradesh", "lat": 22.7196, "lon": 75.8577, "region_type": "metro", "tags": ["Food", "Heritage", "Shopping"]},
    {"name": "Ranchi", "state": "Jharkhand", "lat": 23.3441, "lon": 85.3096, "region_type": "metro", "tags": ["Nature", "Spirituality"]},
    {"name": "Raipur", "state": "Chhattisgarh", "lat": 21.2514, "lon": 81.6296, "region_type": "metro", "tags": ["Nature", "Spirituality"]},
    {"name": "Patna", "state": "Bihar", "lat": 25.5941, "lon": 85.1376, "region_type": "metro", "tags": ["Heritage", "Spirituality"]},
    {"name": "Bodh Gaya", "state": "Bihar", "lat": 24.6961, "lon": 84.9870, "region_type": "pilgrimage", "tags": ["Spirituality", "Heritage"]},
    {"name": "Chandigarh", "state": "Chandigarh", "lat": 30.7333, "lon": 76.7794, "region_type": "metro", "tags": ["Nature", "Shopping", "Food"]},
    {"name": "Agartala", "state": "Tripura", "lat": 23.8315, "lon": 91.2868, "region_type": "heritage", "tags": ["Heritage", "Nature"]},
    {"name": "Imphal", "state": "Manipur", "lat": 24.8170, "lon": 93.9368, "region_type": "hill_station", "tags": ["Nature", "Heritage"]},
    {"name": "Aizawl", "state": "Mizoram", "lat": 23.7271, "lon": 92.7176, "region_type": "hill_station", "tags": ["Nature", "Adventure"]},
    {"name": "Kohima", "state": "Nagaland", "lat": 25.6751, "lon": 94.1086, "region_type": "hill_station", "tags": ["Nature", "Heritage"]},
]

# Detailed curated datasets for flagship destinations across India
CURATED_DESTINATION_DATA: Dict[str, Dict[str, Any]] = {
    "jaipur": {
        "attractions": [
            {"name": "Amer Fort", "category": "Fort & Palace", "interests": ["Heritage", "Adventure"], "lat": 26.9855, "lon": 75.8513, "entry_fee_inr": 100, "avg_visit_mins": 150, "is_indoor": False, "description": "Iconic hilltop Rajputana fort overlooking Maota Lake with Sheesh Mahal mirror palace.", "rating": 4.8},
            {"name": "Hawa Mahal", "category": "Heritage Monument", "interests": ["Heritage", "Shopping"], "lat": 26.9239, "lon": 75.8267, "entry_fee_inr": 50, "avg_visit_mins": 75, "is_indoor": True, "description": "Palace of Winds with 953 honeycomb jharokha windows in the Pink City core.", "rating": 4.7},
            {"name": "City Palace Jaipur", "category": "Palace & Museum", "interests": ["Heritage"], "lat": 26.9258, "lon": 75.8237, "entry_fee_inr": 300, "avg_visit_mins": 120, "is_indoor": True, "description": "Royal courtyard complex housing Mubarak Mahal textile museum and Peacock Gate.", "rating": 4.6},
            {"name": "Jantar Mantar", "category": "UNESCO Observatory", "interests": ["Heritage"], "lat": 26.9248, "lon": 75.8246, "entry_fee_inr": 50, "avg_visit_mins": 75, "is_indoor": False, "description": "18th-century astronomical observatory with the world's largest stone sundial.", "rating": 4.6},
            {"name": "Nahargarh Fort", "category": "Sunset Viewpoint", "interests": ["Heritage", "Nature"], "lat": 26.9373, "lon": 75.8155, "entry_fee_inr": 50, "avg_visit_mins": 105, "is_indoor": False, "description": "Aravalli ridge fort offering panoramic sunset views across Jaipur skyline.", "rating": 4.7},
            {"name": "Jal Mahal", "category": "Lakeside Monument", "interests": ["Nature", "Heritage"], "lat": 26.9530, "lon": 75.8461, "entry_fee_inr": 0, "avg_visit_mins": 45, "is_indoor": False, "description": "Scenic water palace sitting in the middle of Man Sagar Lake.", "rating": 4.5},
            {"name": "Albert Hall Museum", "category": "Museum", "interests": ["Heritage"], "lat": 26.9116, "lon": 75.8194, "entry_fee_inr": 50, "avg_visit_mins": 90, "is_indoor": True, "description": "Indo-Saracenic state museum featuring miniature paintings, carpets, and artifacts.", "rating": 4.6},
            {"name": "Birla Mandir Jaipur", "category": "Temple", "interests": ["Spirituality", "Heritage"], "lat": 26.8920, "lon": 75.8153, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": True, "description": "White marble Lakshmi Narayan temple nestled beneath Moti Dungri hill.", "rating": 4.7},
            {"name": "Johari Bazaar & Bapu Bazaar", "category": "Heritage Market", "interests": ["Shopping", "Food"], "lat": 26.9201, "lon": 75.8266, "entry_fee_inr": 0, "avg_visit_mins": 110, "is_indoor": False, "description": "Vibrant Pink City lanes famous for Bandhani textiles, mojris, lac bangles, and street kachoris.", "rating": 4.5},
            {"name": "Patrika Gate", "category": "Cultural Landmark", "interests": ["Heritage", "Nature"], "lat": 26.8427, "lon": 75.8027, "entry_fee_inr": 0, "avg_visit_mins": 45, "is_indoor": False, "description": "Hand-painted nine-pavilion gateway showcasing Rajasthani art and architecture.", "rating": 4.6},
        ],
        "hotels": [
            {"name": "Zostel Jaipur", "tier": "Budget", "price_per_night_inr": 1200, "lat": 26.9219, "lon": 75.8240, "rating": 4.5, "amenities": ["Wi-Fi", "Rooftop", "AC"]},
            {"name": "Pearl Palace Heritage", "tier": "Mid-Range", "price_per_night_inr": 3400, "lat": 26.9145, "lon": 75.7925, "rating": 4.7, "amenities": ["Breakfast", "Heritage Decor", "AC"]},
            {"name": "Alsisar Haveli", "tier": "Luxury", "price_per_night_inr": 8800, "lat": 26.9214, "lon": 75.8012, "rating": 4.8, "amenities": ["Pool", "Courtyard Dining", "Spa"]},
        ],
        "restaurants": [
            {"name": "Laxmi Misthan Bhandar (LMB)", "cuisine": "Rajasthani & Mithai", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 450, "lat": 26.9204, "lon": 75.8271, "rating": 4.5},
            {"name": "Rawat Mishtan Bhandar", "cuisine": "North Indian Snacks", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 250, "lat": 26.9195, "lon": 75.7955, "rating": 4.6},
            {"name": "Spice Court", "cuisine": "Rajasthani & Mughlai", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 700, "lat": 26.9061, "lon": 75.7879, "rating": 4.5},
            {"name": "Tapri Central", "cuisine": "Cafe & Indian Fusion", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 400, "lat": 26.9044, "lon": 75.8031, "rating": 4.7},
        ],
    },
    "goa": {
        "attractions": [
            {"name": "Fort Aguada", "category": "Coastal Fort", "interests": ["Heritage", "Beaches"], "lat": 15.4922, "lon": 73.7736, "entry_fee_inr": 25, "avg_visit_mins": 90, "is_indoor": False, "description": "17th-century Portuguese fort with lighthouse overlooking the Arabian Sea.", "rating": 4.6},
            {"name": "Baga & Calangute Beachfront", "category": "Beach", "interests": ["Beaches", "Adventure", "Food"], "lat": 15.5553, "lon": 73.7517, "entry_fee_inr": 0, "avg_visit_mins": 120, "is_indoor": False, "description": "Lively North Goa shoreline known for water sports and beach shacks.", "rating": 4.4},
            {"name": "Basilica of Bom Jesus", "category": "UNESCO Heritage Church", "interests": ["Heritage", "Spirituality"], "lat": 15.5009, "lon": 73.9116, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": True, "description": "Baroque 1605 UNESCO World Heritage church in Old Goa.", "rating": 4.8},
            {"name": "Fontainhas Latin Quarter", "category": "Heritage Walk", "interests": ["Heritage", "Shopping", "Food"], "lat": 15.4959, "lon": 73.8305, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Colourful Portuguese-era lanes in Panaji with bakeries and art galleries.", "rating": 4.7},
            {"name": "Chapora Fort", "category": "Cliff Viewpoint", "interests": ["Heritage", "Nature", "Beaches"], "lat": 15.6064, "lon": 73.7365, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Red laterite fort offering sweeping views over Vagator Beach.", "rating": 4.6},
            {"name": "Anjuna Flea & Coastal Strip", "category": "Beach & Market", "interests": ["Beaches", "Shopping"], "lat": 15.5736, "lon": 73.7407, "entry_fee_inr": 0, "avg_visit_mins": 100, "is_indoor": False, "description": "Rocky cove beach famous for sunset cafes and handicraft stalls.", "rating": 4.5},
            {"name": "Goa State Museum", "category": "Museum", "interests": ["Heritage"], "lat": 15.4914, "lon": 73.8336, "entry_fee_inr": 20, "avg_visit_mins": 75, "is_indoor": True, "description": "Cultural museum showcasing Goan sculptures, manuscripts, and maritime history.", "rating": 4.3},
            {"name": "Dona Paula Jetty", "category": "Sea Viewpoint", "interests": ["Beaches", "Nature"], "lat": 15.4530, "lon": 73.8012, "entry_fee_inr": 50, "avg_visit_mins": 60, "is_indoor": False, "description": "Promontory overlooking the confluence of Mandovi and Zuari rivers.", "rating": 4.4},
            {"name": "Mangueshi Temple", "category": "Temple", "interests": ["Spirituality", "Heritage"], "lat": 15.4437, "lon": 73.9675, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": True, "description": "Serene historic Shiva temple set amidst lush Ponda hills.", "rating": 4.7},
        ],
        "hotels": [
            {"name": "The Hosteller Goa Anjuna", "tier": "Budget", "price_per_night_inr": 1350, "lat": 15.5812, "lon": 73.7448, "rating": 4.5, "amenities": ["Pool", "Wi-Fi", "AC"]},
            {"name": "Casa Vagator Boutique Stay", "tier": "Mid-Range", "price_per_night_inr": 3800, "lat": 15.5982, "lon": 73.7435, "rating": 4.6, "amenities": ["Breakfast", "Pool", "Near Beach"]},
            {"name": "Taj Fort Aguada Resort & Spa", "tier": "Luxury", "price_per_night_inr": 12500, "lat": 15.4955, "lon": 73.7705, "rating": 4.8, "amenities": ["Sea View", "Spa", "Private Beach Access"]},
        ],
        "restaurants": [
            {"name": "Vinayak Family Restaurant", "cuisine": "Goan Seafood & Thali", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 450, "lat": 15.5761, "lon": 73.7582, "rating": 4.6},
            {"name": "Navtara Veg Restaurant", "cuisine": "South & North Indian Pure Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 280, "lat": 15.5432, "lon": 73.7654, "rating": 4.4},
            {"name": "Gunpowder Assagao", "cuisine": "Coastal & South Indian", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 750, "lat": 15.5931, "lon": 73.7712, "rating": 4.7},
            {"name": "Cafe Bhonsle Panaji", "cuisine": "Goan Vegetarian Classics", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 200, "lat": 15.4986, "lon": 73.8271, "rating": 4.5},
        ],
    },
    "varanasi": {
        "attractions": [
            {"name": "Kashi Vishwanath Corridor", "category": "Sacred Temple", "interests": ["Spirituality", "Heritage"], "lat": 25.3109, "lon": 83.0107, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": True, "description": "Revered Jyotirlinga shrine connected directly to the Ganga ghats.", "rating": 4.9},
            {"name": "Dashashwamedh Ghat (Ganga Aarti)", "category": "River Ghat", "interests": ["Spirituality", "Heritage"], "lat": 25.3069, "lon": 83.0103, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Main ghat hosting the iconic evening Ganga Aarti ritual.", "rating": 4.9},
            {"name": "Assi Ghat", "category": "River Ghat", "interests": ["Spirituality", "Nature"], "lat": 25.2889, "lon": 83.0065, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Southernmost major ghat famous for sunrise Subah-e-Banaras.", "rating": 4.7},
            {"name": "Sarnath Archaeological Site & Museum", "category": "Buddhist Heritage", "interests": ["Heritage", "Spirituality"], "lat": 25.3811, "lon": 83.0214, "entry_fee_inr": 30, "avg_visit_mins": 120, "is_indoor": True, "description": "Dhamek Stupa and Ashoka Lion Capital museum where Buddha gave his first sermon.", "rating": 4.7},
            {"name": "Ramnagar Fort", "category": "Riverside Fort & Museum", "interests": ["Heritage"], "lat": 25.2698, "lon": 83.0252, "entry_fee_inr": 50, "avg_visit_mins": 90, "is_indoor": True, "description": "18th-century sandstone fort and vintage royal museum across the Ganga.", "rating": 4.3},
            {"name": "Sankat Mochan Hanuman Temple", "category": "Temple", "interests": ["Spirituality"], "lat": 25.2818, "lon": 82.9999, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": True, "description": "Historic temple founded by saint-poet Tulsidas.", "rating": 4.8},
            {"name": "Bharat Kala Bhavan Museum (BHU)", "category": "Art & History Museum", "interests": ["Heritage"], "lat": 25.2677, "lon": 82.9913, "entry_fee_inr": 20, "avg_visit_mins": 90, "is_indoor": True, "description": "University museum preserving Banarasi textiles, sculptures, and paintings.", "rating": 4.6},
            {"name": "Vishwanath Gali & Thatheri Bazaar", "category": "Heritage Market", "interests": ["Shopping", "Food"], "lat": 25.3116, "lon": 83.0091, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Bustling old-city lanes for Banarasi silk sarees, brassware, and malaiyo.", "rating": 4.5},
        ],
        "hotels": [
            {"name": "Stops Hostel Varanasi", "tier": "Budget", "price_per_night_inr": 950, "lat": 25.2995, "lon": 83.0038, "rating": 4.5, "amenities": ["Wi-Fi", "Common Lounge", "AC"]},
            {"name": "Hotel Alka (Meer Ghat)", "tier": "Mid-Range", "price_per_night_inr": 3200, "lat": 25.3086, "lon": 83.0112, "rating": 4.5, "amenities": ["Ganga View", "Veg Kitchen", "AC"]},
            {"name": "BrijRama Palace", "tier": "Luxury", "price_per_night_inr": 14000, "lat": 25.3059, "lon": 83.0101, "rating": 4.8, "amenities": ["Heritage Ghat Property", "Boat Transfer", "Fine Dining"]},
        ],
        "restaurants": [
            {"name": "Kashi Chat Bhandar", "cuisine": "Banarasi Street Food", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 180, "lat": 25.3083, "lon": 83.0074, "rating": 4.6},
            {"name": "Deena Chaat Bhandar", "cuisine": "North Indian Pure Veg", "dietary_tags": ["Veg"], "avg_meal_cost_inr": 200, "lat": 25.3095, "lon": 83.0042, "rating": 4.5},
            {"name": "Pizzeria Vaatika Cafe", "cuisine": "Italian & Indian Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 420, "lat": 25.2896, "lon": 83.0063, "rating": 4.6},
            {"name": "Baati Chokha Restaurant", "cuisine": "Traditional Purvanchal Thali", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 350, "lat": 25.3238, "lon": 82.9879, "rating": 4.6},
        ],
    },
    "manali": {
        "attractions": [
            {"name": "Hadimba Devi Temple", "category": "Cedar Forest Temple", "interests": ["Spirituality", "Heritage", "Nature"], "lat": 32.2484, "lon": 77.1809, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": True, "description": "16th-century pagoda-style wooden temple amidst towering deodar trees.", "rating": 4.8},
            {"name": "Solang Valley", "category": "Adventure Valley", "interests": ["Adventure", "Nature"], "lat": 32.3168, "lon": 77.1571, "entry_fee_inr": 0, "avg_visit_mins": 180, "is_indoor": False, "description": "Alpine meadow famous for paragliding, zorbing, and winter snow activities.", "rating": 4.7},
            {"name": "Jogini Waterfall Trail", "category": "Waterfall Trek", "interests": ["Nature", "Adventure"], "lat": 32.2738, "lon": 77.1873, "entry_fee_inr": 0, "avg_visit_mins": 135, "is_indoor": False, "description": "Scenic forest walk from Vashisht village to a cascading Himalayan fall.", "rating": 4.7},
            {"name": "Vashisht Hot Water Springs", "category": "Temple & Hot Springs", "interests": ["Spirituality", "Nature"], "lat": 32.2654, "lon": 77.1875, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Natural geothermal sulphur springs next to an ancient stone temple.", "rating": 4.5},
            {"name": "Old Manali & Manu Temple", "category": "Heritage Village", "interests": ["Spirituality", "Food", "Shopping"], "lat": 32.2564, "lon": 77.1815, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Riverside cafes, apple orchards, and the hillside shrine dedicated to Sage Manu.", "rating": 4.6},
            {"name": "Museum of Himachal Culture & Folk Art", "category": "Museum", "interests": ["Heritage"], "lat": 32.2471, "lon": 77.1821, "entry_fee_inr": 30, "avg_visit_mins": 60, "is_indoor": True, "description": "Compact indoor museum preserving Himachali masks, instruments, and house models.", "rating": 4.3},
            {"name": "Mall Road Manali", "category": "Mountain Market", "interests": ["Shopping", "Food"], "lat": 32.2432, "lon": 77.1892, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Central promenade for Kullu shawls, woollens, and hot momos.", "rating": 4.4},
            {"name": "Naggar Castle", "category": "Heritage Castle", "interests": ["Heritage", "Nature"], "lat": 32.1142, "lon": 77.1670, "entry_fee_inr": 30, "avg_visit_mins": 100, "is_indoor": True, "description": "15th-century stone-and-timber Kathkuni castle overlooking the Beas Valley.", "rating": 4.7},
        ],
        "hotels": [
            {"name": "The Hosteller Old Manali", "tier": "Budget", "price_per_night_inr": 1100, "lat": 32.2549, "lon": 77.1822, "rating": 4.6, "amenities": ["Mountain View", "Cafe", "Wi-Fi"]},
            {"name": "Apple Country Resort", "tier": "Mid-Range", "price_per_night_inr": 3600, "lat": 32.2512, "lon": 77.1778, "rating": 4.5, "amenities": ["Heater", "Breakfast", "Orchard View"]},
            {"name": "Span Resort & Spa", "tier": "Luxury", "price_per_night_inr": 11500, "lat": 32.1528, "lon": 77.1691, "rating": 4.8, "amenities": ["Riverside", "Spa", "Heated Lounge"]},
        ],
        "restaurants": [
            {"name": "Cafe 1947", "cuisine": "Italian & Continental", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 500, "lat": 32.2541, "lon": 77.1846, "rating": 4.6},
            {"name": "Johnson's Cafe", "cuisine": "Himachali Trout & Cafe", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 650, "lat": 32.2463, "lon": 77.1869, "rating": 4.5},
            {"name": "Shree Ganesh Pure Veg Bhojanalaya", "cuisine": "North Indian Thali", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 250, "lat": 32.2435, "lon": 77.1890, "rating": 4.4},
            {"name": "Drifters' Cafe", "cuisine": "All-Day Breakfast & Tibetan", "dietary_tags": ["Veg", "Non-Veg", "Jain"], "avg_meal_cost_inr": 420, "lat": 32.2557, "lon": 77.1831, "rating": 4.6},
        ],
    },
    "kochi": {
        "attractions": [
            {"name": "Fort Kochi Chinese Fishing Nets", "category": "Coastal Landmark", "interests": ["Heritage", "Beaches", "Nature"], "lat": 9.9686, "lon": 76.2429, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": False, "description": "Iconic cantilevered fishing nets along Vasco da Gama Square promenade.", "rating": 4.6},
            {"name": "Mattancherry Palace (Dutch Palace)", "category": "Heritage Museum", "interests": ["Heritage"], "lat": 9.9583, "lon": 76.2593, "entry_fee_inr": 10, "avg_visit_mins": 75, "is_indoor": True, "description": "16th-century palace showcasing Kerala murals and royal Kochi portraits.", "rating": 4.5},
            {"name": "Paradesi Synagogue & Jew Town", "category": "Heritage & Shopping", "interests": ["Heritage", "Spirituality", "Shopping"], "lat": 9.9576, "lon": 76.2594, "entry_fee_inr": 10, "avg_visit_mins": 75, "is_indoor": True, "description": "Oldest active Commonwealth synagogue surrounded by spice and antique shops.", "rating": 4.6},
            {"name": "St. Francis CSI Church", "category": "Historic Church", "interests": ["Heritage", "Spirituality"], "lat": 9.9659, "lon": 76.2414, "entry_fee_inr": 0, "avg_visit_mins": 45, "is_indoor": True, "description": "1503 European church marking Fort Kochi's maritime history.", "rating": 4.6},
            {"name": "Kerala Folklore Museum", "category": "Cultural Museum", "interests": ["Heritage"], "lat": 9.9333, "lon": 76.2989, "entry_fee_inr": 100, "avg_visit_mins": 90, "is_indoor": True, "description": "Three-storey traditional wooden museum with Kathakali costumes and antiques.", "rating": 4.7},
            {"name": "Marine Drive Kochi", "category": "Waterfront Walk", "interests": ["Nature", "Shopping", "Food"], "lat": 9.9776, "lon": 76.2764, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Backwater promenade with Rainbow Bridge and sunset ferry views.", "rating": 4.5},
            {"name": "Cherai Beach", "category": "Beach", "interests": ["Beaches", "Nature"], "lat": 10.1416, "lon": 76.1783, "entry_fee_inr": 0, "avg_visit_mins": 120, "is_indoor": False, "description": "Calm golden shoreline on Vypin Island bordered by coconut groves.", "rating": 4.6},
        ],
        "hotels": [
            {"name": "Zostel Kochi (Fort Kochi)", "tier": "Budget", "price_per_night_inr": 1150, "lat": 9.9632, "lon": 76.2441, "rating": 4.6, "amenities": ["Wi-Fi", "Garden Courtyard", "AC"]},
            {"name": "Forte Kochi Boutique Hotel", "tier": "Mid-Range", "price_per_night_inr": 4200, "lat": 9.9665, "lon": 76.2421, "rating": 4.7, "amenities": ["Pool", "Heritage Stay", "Breakfast"]},
            {"name": "Brunton Boatyard", "tier": "Luxury", "price_per_night_inr": 13500, "lat": 9.9682, "lon": 76.2454, "rating": 4.8, "amenities": ["Harbour View", "Pool", "Fine Dining"]},
        ],
        "restaurants": [
            {"name": "Kashi Art Cafe", "cuisine": "Art Cafe & Kerala Fusion", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 480, "lat": 9.9652, "lon": 76.2439, "rating": 4.7},
            {"name": "Brindhavan Pure Veg Restaurant", "cuisine": "Kerala Sadya & South Indian", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 260, "lat": 9.9718, "lon": 76.2837, "rating": 4.5},
            {"name": "Fort House Seafood Courtyard", "cuisine": "Malabar Seafood", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 650, "lat": 9.9693, "lon": 76.2471, "rating": 4.6},
        ],
    },
    "hyderabad": {
        "attractions": [
            {"name": "Charminar & Laad Bazaar", "category": "Monument & Market", "interests": ["Heritage", "Shopping", "Food"], "lat": 17.3616, "lon": 78.4747, "entry_fee_inr": 25, "avg_visit_mins": 90, "is_indoor": False, "description": "1591 four-minaret icon surrounded by historic bangle and pearl markets.", "rating": 4.7},
            {"name": "Golconda Fort", "category": "Citadel Fort", "interests": ["Heritage", "Adventure"], "lat": 17.3833, "lon": 78.4011, "entry_fee_inr": 25, "avg_visit_mins": 150, "is_indoor": False, "description": "Granite hilltop fortress known for acoustic clapping portico and panoramic views.", "rating": 4.7},
            {"name": "Salar Jung Museum", "category": "National Museum", "interests": ["Heritage"], "lat": 17.3714, "lon": 78.4804, "entry_fee_inr": 50, "avg_visit_mins": 135, "is_indoor": True, "description": "One of India's largest art museums housing the Veiled Rebecca and musical clock.", "rating": 4.6},
            {"name": "Chowmahalla Palace", "category": "Royal Palace", "interests": ["Heritage"], "lat": 17.3578, "lon": 78.4717, "entry_fee_inr": 80, "avg_visit_mins": 90, "is_indoor": True, "description": "Nizams' ceremonial palace complex with Khilwat Mubarak grand chandelier hall.", "rating": 4.7},
            {"name": "Hussain Sagar Lake & Lumbini Park", "category": "Urban Lake", "interests": ["Nature", "Food"], "lat": 17.4239, "lon": 78.4738, "entry_fee_inr": 20, "avg_visit_mins": 90, "is_indoor": False, "description": "Heart-shaped lake with the monolithic Buddha statue and breezy Necklace Road.", "rating": 4.5},
            {"name": "Birla Mandir Hyderabad", "category": "Hilltop Temple", "interests": ["Spirituality", "Heritage"], "lat": 17.4062, "lon": 78.4691, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": True, "description": "White marble temple atop Kala Pahad overlooking Hussain Sagar.", "rating": 4.8},
            {"name": "Qutb Shahi Tombs", "category": "Heritage Garden", "interests": ["Heritage", "Nature"], "lat": 17.3949, "lon": 78.3968, "entry_fee_inr": 10, "avg_visit_mins": 90, "is_indoor": False, "description": "Restored Indo-Persian domed mausoleums set in quiet landscaped gardens.", "rating": 4.6},
        ],
        "hotels": [
            {"name": "The Hosteller Hyderabad", "tier": "Budget", "price_per_night_inr": 1050, "lat": 17.4342, "lon": 78.4071, "rating": 4.5, "amenities": ["Wi-Fi", "Cafe", "AC"]},
            {"name": "Minerva Grand Banjara Hills", "tier": "Mid-Range", "price_per_night_inr": 3500, "lat": 17.4156, "lon": 78.4482, "rating": 4.5, "amenities": ["Breakfast", "Central Access", "AC"]},
            {"name": "Taj Falaknuma Palace", "tier": "Luxury", "price_per_night_inr": 18000, "lat": 17.3313, "lon": 78.4675, "rating": 4.9, "amenities": ["Heritage Palace", "Spa", "Royal Dining"]},
        ],
        "restaurants": [
            {"name": "Chutneys (Banjara Hills)", "cuisine": "South Indian Pure Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 350, "lat": 17.4184, "lon": 78.4465, "rating": 4.6},
            {"name": "Paradise / Bawarchi Biryani", "cuisine": "Hyderabadi Cuisine", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 450, "lat": 17.4068, "lon": 78.4979, "rating": 4.5},
            {"name": "Bikanervala Pure Veg", "cuisine": "North Indian & Mithai", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 320, "lat": 17.4197, "lon": 78.4481, "rating": 4.4},
        ],
    },
    "mumbai": {
        "attractions": [
            {"name": "Gateway of India", "category": "Monument", "interests": ["Heritage", "Beaches"], "lat": 18.9220, "lon": 72.8347, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": False, "description": "Iconic basalt triumphal arch on Apollo Bunder waterfront.", "rating": 4.7},
            {"name": "Chhatrapati Shivaji Maharaj Vastu Sangrahalaya", "category": "Museum", "interests": ["Heritage"], "lat": 18.9269, "lon": 72.8326, "entry_fee_inr": 100, "avg_visit_mins": 120, "is_indoor": True, "description": "Premier Indo-Saracenic art and history museum in Fort.", "rating": 4.8},
            {"name": "Marine Drive Promenade", "category": "Seafront Boulevard", "interests": ["Beaches", "Nature"], "lat": 18.9432, "lon": 72.8235, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Queen's Necklace crescent bay walk ideal at sunset.", "rating": 4.8},
            {"name": "Elephanta Caves Ferry & Caves", "category": "UNESCO Rock-Cut Caves", "interests": ["Heritage", "Spirituality", "Adventure"], "lat": 18.9633, "lon": 72.9315, "entry_fee_inr": 40, "avg_visit_mins": 180, "is_indoor": True, "description": "Ancient Shiva rock-cut cave temples reached by boat from Gateway of India.", "rating": 4.6},
            {"name": "Siddhivinayak Temple", "category": "Temple", "interests": ["Spirituality"], "lat": 19.0170, "lon": 72.8304, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": True, "description": "Revered Ganesha temple in Prabhadevi.", "rating": 4.8},
            {"name": "Colaba Causeway & Kala Ghoda", "category": "Art & Market District", "interests": ["Shopping", "Heritage", "Food"], "lat": 18.9260, "lon": 72.8321, "entry_fee_inr": 0, "avg_visit_mins": 105, "is_indoor": False, "description": "Historic galleries, cafes, and street boutiques in South Mumbai.", "rating": 4.6},
            {"name": "Juhu Beach", "category": "Beach", "interests": ["Beaches", "Food"], "lat": 19.0988, "lon": 72.8264, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Popular western suburbs coastline famous for pav bhaji and bhel puri stalls.", "rating": 4.4},
        ],
        "hotels": [
            {"name": "Backpacker Panda Colaba", "tier": "Budget", "price_per_night_inr": 1400, "lat": 18.9182, "lon": 72.8305, "rating": 4.4, "amenities": ["Wi-Fi", "AC", "Near Gateway"]},
            {"name": "Residency Hotel Fort", "tier": "Mid-Range", "price_per_night_inr": 4500, "lat": 18.9367, "lon": 72.8351, "rating": 4.5, "amenities": ["Breakfast", "Central Fort", "AC"]},
            {"name": "The Taj Mahal Palace Mumbai", "tier": "Luxury", "price_per_night_inr": 19500, "lat": 18.9217, "lon": 72.8330, "rating": 4.9, "amenities": ["Sea View", "Pool", "Heritage Luxury"]},
        ],
        "restaurants": [
            {"name": "Shree Thaker Bhojanalay", "cuisine": "Gujarati & Jain Thali", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 600, "lat": 18.9482, "lon": 72.8295, "rating": 4.7},
            {"name": "Britannia & Co.", "cuisine": "Parsi & Irani Cafe", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 750, "lat": 18.9355, "lon": 72.8407, "rating": 4.6},
            {"name": "Sardar Pav Bhaji", "cuisine": "Mumbai Street Classics", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 250, "lat": 18.9726, "lon": 72.8147, "rating": 4.5},
        ],
    },
    "new delhi": {
        "attractions": [
            {"name": "Red Fort (Lal Qila)", "category": "UNESCO Fort", "interests": ["Heritage"], "lat": 28.6562, "lon": 77.2410, "entry_fee_inr": 50, "avg_visit_mins": 120, "is_indoor": False, "description": "Mughal sandstone fortress housing historic pavilions and museums.", "rating": 4.7},
            {"name": "Humayun's Tomb", "category": "UNESCO Heritage Garden", "interests": ["Heritage", "Nature"], "lat": 28.5933, "lon": 77.2507, "entry_fee_inr": 40, "avg_visit_mins": 105, "is_indoor": False, "description": "Charbagh garden mausoleum inspiring the Taj Mahal.", "rating": 4.8},
            {"name": "Qutub Minar", "category": "UNESCO Monument", "interests": ["Heritage"], "lat": 28.5245, "lon": 77.1855, "entry_fee_inr": 40, "avg_visit_mins": 90, "is_indoor": False, "description": "73-metre victory tower and Iron Pillar in Mehrauli archaeological park.", "rating": 4.7},
            {"name": "India Gate & Kartavya Path", "category": "National Memorial", "interests": ["Heritage", "Nature"], "lat": 28.6129, "lon": 77.2295, "entry_fee_inr": 0, "avg_visit_mins": 60, "is_indoor": False, "description": "Ceremonial boulevard and war memorial illuminated in the evening.", "rating": 4.7},
            {"name": "Akshardham Temple", "category": "Cultural & Spiritual Complex", "interests": ["Spirituality", "Heritage"], "lat": 28.6127, "lon": 77.2773, "entry_fee_inr": 0, "avg_visit_mins": 150, "is_indoor": True, "description": "Carved sandstone spiritual complex with exhibition halls and musical fountain.", "rating": 4.9},
            {"name": "National Museum New Delhi", "category": "Museum", "interests": ["Heritage"], "lat": 28.6119, "lon": 77.2193, "entry_fee_inr": 20, "avg_visit_mins": 120, "is_indoor": True, "description": "Harappan artifacts, Buddhist relics, and miniature galleries near Janpath.", "rating": 4.6},
            {"name": "Chandni Chowk & Jama Masjid", "category": "Heritage Market", "interests": ["Shopping", "Food", "Heritage"], "lat": 28.6507, "lon": 77.2334, "entry_fee_inr": 0, "avg_visit_mins": 120, "is_indoor": False, "description": "Historic Old Delhi spice market, Paranthe Wali Gali, and grand mosque.", "rating": 4.6},
            {"name": "Lodhi Garden & Khan Market", "category": "Park & Lifestyle Hub", "interests": ["Nature", "Shopping", "Food"], "lat": 28.5931, "lon": 77.2197, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Lush 15th-century tomb park adjacent to bookstores and cafes.", "rating": 4.7},
        ],
        "hotels": [
            {"name": "Zostel Delhi (Paharganj)", "tier": "Budget", "price_per_night_inr": 1100, "lat": 28.6438, "lon": 77.2145, "rating": 4.4, "amenities": ["Metro Access", "Wi-Fi", "AC"]},
            {"name": "The Hans New Delhi", "tier": "Mid-Range", "price_per_night_inr": 4400, "lat": 28.6289, "lon": 77.2244, "rating": 4.4, "amenities": ["Connaught Place", "Breakfast", "AC"]},
            {"name": "The Imperial New Delhi", "tier": "Luxury", "price_per_night_inr": 16500, "lat": 28.6256, "lon": 77.2185, "rating": 4.9, "amenities": ["Heritage Hotel", "Pool", "Spa"]},
        ],
        "restaurants": [
            {"name": "Saravana Bhavan (Janpath)", "cuisine": "South Indian Pure Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 350, "lat": 28.6288, "lon": 77.2198, "rating": 4.6},
            {"name": "Haldiram's Chandni Chowk", "cuisine": "North Indian & Chaats", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 280, "lat": 28.6560, "lon": 77.2299, "rating": 4.4},
            {"name": "Karim's Jama Masjid", "cuisine": "Mughlai Heritage", "dietary_tags": ["Non-Veg"], "avg_meal_cost_inr": 500, "lat": 28.6499, "lon": 77.2339, "rating": 4.5},
        ],
    },
    "bengaluru": {
        "attractions": [
            {"name": "Lalbagh Botanical Garden", "category": "Botanical Garden", "interests": ["Nature"], "lat": 12.9507, "lon": 77.5848, "entry_fee_inr": 30, "avg_visit_mins": 105, "is_indoor": False, "description": "240-acre heritage garden featuring a Victorian Glass House and centuries-old trees.", "rating": 4.7},
            {"name": "Cubbon Park & Vidhana Soudha", "category": "Park & Landmark", "interests": ["Nature", "Heritage"], "lat": 12.9764, "lon": 77.5929, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Green lung of Bengaluru beside Neo-Dravidian legislative architecture.", "rating": 4.7},
            {"name": "Bangalore Palace", "category": "Royal Palace", "interests": ["Heritage"], "lat": 12.9988, "lon": 77.5921, "entry_fee_inr": 240, "avg_visit_mins": 90, "is_indoor": True, "description": "Tudor-style palace with carved woodwork and royal Wodeyar memorabilia.", "rating": 4.4},
            {"name": "ISKCON Temple Bangalore", "category": "Temple", "interests": ["Spirituality"], "lat": 13.0098, "lon": 77.5511, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": True, "description": "Hilltop Krishna temple complex in Rajajinagar.", "rating": 4.8},
            {"name": "Visvesvaraya Industrial & Technological Museum", "category": "Science Museum", "interests": ["Heritage", "Nature"], "lat": 12.9752, "lon": 77.5963, "entry_fee_inr": 95, "avg_visit_mins": 105, "is_indoor": True, "description": "Interactive science, space, and engineering museum on Kasturba Road.", "rating": 4.7},
            {"name": "VV Puram Food Street & Commercial Street", "category": "Food & Shopping", "interests": ["Food", "Shopping"], "lat": 12.9488, "lon": 77.5754, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Iconic evening vegetarian khau galli famous for dosas, idlis, and holige.", "rating": 4.6},
        ],
        "hotels": [
            {"name": "Zostel Bangalore (Indiranagar)", "tier": "Budget", "price_per_night_inr": 1150, "lat": 12.9784, "lon": 77.6408, "rating": 4.5, "amenities": ["Wi-Fi", "Metro Access", "Cafe"]},
            {"name": "Bloom Hotel MG Road", "tier": "Mid-Range", "price_per_night_inr": 3900, "lat": 12.9746, "lon": 77.6085, "rating": 4.5, "amenities": ["Breakfast", "Central CBD", "AC"]},
            {"name": "Taj West End", "tier": "Luxury", "price_per_night_inr": 14500, "lat": 12.9844, "lon": 77.5844, "rating": 4.8, "amenities": ["20-Acre Gardens", "Pool", "Spa"]},
        ],
        "restaurants": [
            {"name": "MTR (Mavalli Tiffin Rooms)", "cuisine": "Karnataka Classic Pure Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 280, "lat": 12.9552, "lon": 77.5855, "rating": 4.7},
            {"name": "Vidyarthi Bhavan", "cuisine": "Crispy Masala Dosa", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 180, "lat": 12.9450, "lon": 77.5714, "rating": 4.7},
            {"name": "Koshy's Parade Cafe", "cuisine": "Old Bangalore Continental & Indian", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 550, "lat": 12.9749, "lon": 77.6006, "rating": 4.5},
        ],
    },
    "udaipur": {
        "attractions": [
            {"name": "City Palace Udaipur", "category": "Palace & Museum", "interests": ["Heritage"], "lat": 24.5764, "lon": 73.6835, "entry_fee_inr": 350, "avg_visit_mins": 135, "is_indoor": True, "description": "Granite-and-marble Mewar palace complex rising over Lake Pichola.", "rating": 4.8},
            {"name": "Lake Pichola & Ambrai Ghat", "category": "Lakefront", "interests": ["Nature", "Heritage"], "lat": 24.5784, "lon": 73.6805, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Scenic waterfront promenade facing Jag Mandir and Taj Lake Palace.", "rating": 4.8},
            {"name": "Jagdish Temple", "category": "Heritage Temple", "interests": ["Spirituality", "Heritage"], "lat": 24.5797, "lon": 73.6839, "entry_fee_inr": 0, "avg_visit_mins": 45, "is_indoor": True, "description": "1651 Indo-Aryan carved stone temple near Badi Pol.", "rating": 4.7},
            {"name": "Saheliyon Ki Bari", "category": "Royal Garden", "interests": ["Nature", "Heritage"], "lat": 24.6029, "lon": 73.6852, "entry_fee_inr": 30, "avg_visit_mins": 60, "is_indoor": False, "description": "Marble fountains, lotus pools, and shaded pavilions beside Fateh Sagar.", "rating": 4.6},
            {"name": "Sajjangarh Monsoon Palace", "category": "Hilltop Viewpoint", "interests": ["Nature", "Heritage", "Adventure"], "lat": 24.5936, "lon": 73.6393, "entry_fee_inr": 110, "avg_visit_mins": 100, "is_indoor": False, "description": "Aravalli peak palace overlooking Udaipur's chain of lakes.", "rating": 4.5},
            {"name": "Bagore Ki Haveli Museum", "category": "Haveli Museum", "interests": ["Heritage", "Shopping"], "lat": 24.5797, "lon": 73.6815, "entry_fee_inr": 60, "avg_visit_mins": 75, "is_indoor": True, "description": "18th-century waterfront haveli hosting Dharohar folk dance evenings.", "rating": 4.7},
            {"name": "Fateh Sagar Lake Promenade", "category": "Lake", "interests": ["Nature", "Food"], "lat": 24.6007, "lon": 73.6736, "entry_fee_inr": 0, "avg_visit_mins": 75, "is_indoor": False, "description": "Breezy lakefront drive popular for evening kulhad coffee and street snacks.", "rating": 4.7},
        ],
        "hotels": [
            {"name": "Zostel Udaipur", "tier": "Budget", "price_per_night_inr": 1150, "lat": 24.5802, "lon": 73.6789, "rating": 4.6, "amenities": ["Lake View Rooftop", "Wi-Fi", "AC"]},
            {"name": "Jagat Niwas Palace", "tier": "Mid-Range", "price_per_night_inr": 4500, "lat": 24.5789, "lon": 73.6817, "rating": 4.7, "amenities": ["Lakefront Haveli", "Breakfast", "AC"]},
            {"name": "Taj Lake Palace", "tier": "Luxury", "price_per_night_inr": 24000, "lat": 24.5754, "lon": 73.6799, "rating": 4.9, "amenities": ["Island Palace", "Spa", "Boat Arrival"]},
        ],
        "restaurants": [
            {"name": "Natraj Dining Hall", "cuisine": "Rajasthani & Gujarati Thali", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 350, "lat": 24.5819, "lon": 73.6948, "rating": 4.5},
            {"name": "Ambrai Restaurant", "cuisine": "Mewari & North Indian", "dietary_tags": ["Veg", "Non-Veg"], "avg_meal_cost_inr": 850, "lat": 24.5785, "lon": 73.6806, "rating": 4.7},
            {"name": "Millets of Mewar", "cuisine": "Healthy Local Veg & Jain", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 380, "lat": 24.5792, "lon": 73.6795, "rating": 4.6},
        ],
    },
    "rishikesh": {
        "attractions": [
            {"name": "Triveni Ghat (Ganga Aarti)", "category": "River Ghat", "interests": ["Spirituality", "Nature"], "lat": 30.1033, "lon": 78.2948, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Confluence ghat famed for peaceful evening Ganga Aarti and floating diyas.", "rating": 4.8},
            {"name": "Laxman Jhula & Tapovan Walk", "category": "Riverside Heritage", "interests": ["Spirituality", "Shopping", "Food"], "lat": 30.1257, "lon": 78.3298, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": False, "description": "Iconic riverside stretch lined with ashrams, cafes, and bookshops.", "rating": 4.6},
            {"name": "Parmarth Niketan Ashram", "category": "Ashram", "interests": ["Spirituality"], "lat": 30.1199, "lon": 78.3133, "entry_fee_inr": 0, "avg_visit_mins": 90, "is_indoor": True, "description": "Renowned yoga ashram hosting devotional prayers on Swarg Ashram bank.", "rating": 4.8},
            {"name": "Beatles Ashram (Chaurasi Kutia)", "category": "Heritage & Forest Art", "interests": ["Heritage", "Nature", "Spirituality"], "lat": 30.1128, "lon": 78.3137, "entry_fee_inr": 150, "avg_visit_mins": 105, "is_indoor": False, "description": "Rajaji Tiger Reserve edge ashram with meditation domes and murals.", "rating": 4.6},
            {"name": "Neer Garh Waterfall", "category": "Waterfall Trek", "interests": ["Nature", "Adventure"], "lat": 30.1419, "lon": 78.3266, "entry_fee_inr": 50, "avg_visit_mins": 120, "is_indoor": False, "description": "Tiered turquoise forest waterfall accessible via a short Himalayan trail.", "rating": 4.6},
            {"name": "Shivpuri River Rafting Stretch", "category": "Adventure Sports", "interests": ["Adventure", "Nature"], "lat": 30.1369, "lon": 78.3879, "entry_fee_inr": 600, "avg_visit_mins": 180, "is_indoor": False, "description": "Premier white-water Ganga rafting base with Grade II-III rapids.", "rating": 4.8},
        ],
        "hotels": [
            {"name": "Zostel Rishikesh (Tapovan)", "tier": "Budget", "price_per_night_inr": 950, "lat": 30.1292, "lon": 78.3235, "rating": 4.6, "amenities": ["Yoga Deck", "Wi-Fi", "AC"]},
            {"name": "Divine Resort & Spa", "tier": "Mid-Range", "price_per_night_inr": 3800, "lat": 30.1277, "lon": 78.3264, "rating": 4.5, "amenities": ["Ganga View", "Pure Veg Dining", "AC"]},
            {"name": "Taj Rishikesh Resort & Spa", "tier": "Luxury", "price_per_night_inr": 19000, "lat": 30.1554, "lon": 78.4810, "rating": 4.9, "amenities": ["Private Beachfront", "Spa", "Himalayan View"]},
        ],
        "restaurants": [
            {"name": "Chotiwala Restaurant", "cuisine": "North Indian Sattvic Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 300, "lat": 30.1167, "lon": 78.3137, "rating": 4.4},
            {"name": "Little Buddha Cafe", "cuisine": "Healthy Global & Indian Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 420, "lat": 30.1258, "lon": 78.3282, "rating": 4.6},
            {"name": "The Sitting Elephant", "cuisine": "Riverside Pure Veg", "dietary_tags": ["Veg", "Jain"], "avg_meal_cost_inr": 500, "lat": 30.1281, "lon": 78.3262, "rating": 4.5},
        ],
    },
}


def find_curated_city(query: str) -> Dict[str, Any] | None:
    q = (query or "").strip().lower()
    if not q:
        return None
    for city in INDIA_CITIES:
        if city["name"].lower() == q:
            return city
    for city in INDIA_CITIES:
        if q in city["name"].lower() or city["name"].lower() in q:
            return city
    return None
