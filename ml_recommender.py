import numpy as np
from sklearn.neighbors import NearestNeighbors
from math import radians, cos, sin, asin, sqrt
import pandas as pd

class DonationRecommender:
    def __init__(self):
        self.model = NearestNeighbors(n_neighbors=5, metric='haversine')
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        return km
    
    def get_nearby_ngos(self, user_lat, user_lon, ngos, max_distance_km=50):
        nearby = []
        for ngo in ngos:
            if ngo.latitude and ngo.longitude:
                distance = self.haversine_distance(
                    user_lat, user_lon, 
                    ngo.latitude, ngo.longitude
                )
                if distance <= max_distance_km:
                    nearby.append({
                        'ngo': ngo,
                        'distance': round(distance, 2)
                    })
        
        nearby.sort(key=lambda x: x['distance'])
        return nearby
    
    def get_recommended_items(self, user_lat, user_lon, ngos_with_needs):
        nearby_needs = []
        
        for ngo_data in ngos_with_needs:
            ngo = ngo_data['ngo']
            if ngo.latitude and ngo.longitude:
                distance = self.haversine_distance(
                    user_lat, user_lon,
                    ngo.latitude, ngo.longitude
                )
                
                if distance <= 50:
                    for need in ngo.needs:
                        priority_score = {'high': 3, 'medium': 2, 'low': 1}.get(need.priority, 1)
                        score = priority_score / (distance + 1)
                        
                        nearby_needs.append({
                            'ngo_name': ngo.name,
                            'ngo_id': ngo.id,
                            'item_name': need.item_name,
                            'item_category': need.item_category,
                            'quantity_needed': need.quantity_needed,
                            'priority': need.priority,
                            'distance': round(distance, 2),
                            'score': score,
                            'description': need.description
                        })
        
        nearby_needs.sort(key=lambda x: x['score'], reverse=True)
        return nearby_needs[:10]
    
    def calculate_donation_impact(self, donation_amount, category='general'):
        impact_multipliers = {
            'food': 15,
            'clothing': 10,
            'education': 20,
            'medical': 25,
            'shelter': 30,
            'general': 12
        }
        
        multiplier = impact_multipliers.get(category.lower(), 12)
        impact_value = donation_amount * multiplier
        
        return {
            'impact_value': round(impact_value, 2),
            'people_helped': int(impact_value / 100),
            'category': category
        }
