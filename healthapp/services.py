"""
Gemini API Integration Service
Handles communication with Google's Gemini API for health recommendations
"""

import json
import logging
from typing import Dict, Any
import google.generativeai as genai
from django.conf import settings

logger = logging.getLogger(__name__)


class GeminiHealthAdvisor:
    """
    Service to generate AI-powered health recommendations using Google Gemini API
    """
    
    def __init__(self):
        self.api_key = settings.GOOGLE_GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_health_report(self, health_profile: Dict[str, Any], 
                               questionnaire: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive health report using Gemini AI
        
        Args:
            health_profile: Patient's health profile data
            questionnaire: Patient's questionnaire responses
        
        Returns:
            Dictionary containing diet chart, exercise schedule, and medical precautions
        """
        
        # Build comprehensive prompt
        prompt = self._build_prompt(health_profile, questionnaire)
        
        try:
            # Call Gemini API
            response = self.model.generate_content(prompt)
            
            # Parse response
            structured_data = self._parse_gemini_response(response.text)
            
            logger.info(f"Successfully generated health report for condition: {health_profile.get('condition_type')}")
            return structured_data
            
        except Exception as e:
            logger.error(f"Error generating health report: {str(e)}")
            raise
    
    def _build_prompt(self, health_profile: Dict[str, Any], 
                     questionnaire: Dict[str, Any]) -> str:
        """
        Build a detailed prompt for Gemini AI
        """
        
        condition = health_profile.get('condition_type', 'unknown')
        symptoms = health_profile.get('current_symptoms', '')
        
        if condition == 'heart':
            stage = health_profile.get('heart_stage', 'unknown')
            subtype = health_profile.get('heart_subtype', 'General Heart Disease')
            condition_details = f"Heart Disease - {subtype} ({stage})"
        else:  # cancer
            cancer_type = health_profile.get('cancer_type', 'unknown')
            stage = health_profile.get('cancer_stage', 'unknown')
            condition_details = f"{cancer_type} Cancer ({stage})"
        
        # Build comprehensive prompt
        prompt = f"""
You are a world-class clinical nutritionist and health advisor specializing in {condition} disease management.

PATIENT PROFILE:
- Condition: {condition_details}
- Current Symptoms: {symptoms}
- Age: {health_profile.get('age', 'N/A')}
- BMI: {health_profile.get('bmi', 'N/A')}
- Medications: {health_profile.get('medication_list', 'Not specified')}
- Allergies: {health_profile.get('allergies', 'None')}

LIFESTYLE INFORMATION:
- Vegetarian: {questionnaire.get('vegetarian', False)}
- Exercise Frequency: {questionnaire.get('exercise_frequency', 'Not specified')}
- Sleep Hours: {questionnaire.get('sleep_hours', 'N/A')}
- Stress Level (1-10): {questionnaire.get('stress_level', 'N/A')}
- Sleep Quality: {questionnaire.get('sleep_quality', 'Not specified')}
- Allergic Foods: {questionnaire.get('allergic_foods', 'None')}
- Disliked Foods: {questionnaire.get('disliked_foods', 'None')}

Please provide a comprehensive health management plan in the following JSON format. Be specific and actionable:

{{
    "diet_chart": {{
        "introduction": "Brief overview of dietary recommendations",
        "food_categories": {{
            "highly_recommended": [
                {{"name": "Food name", "benefits": "Health benefits", "serving": "Daily serving"}}
            ],
            "moderately_recommended": [
                {{"name": "Food name", "benefits": "Health benefits", "serving": "Weekly serving"}}
            ],
            "avoid": [
                {{"name": "Food name", "reason": "Why to avoid", "alternative": "Recommended alternative"}}
            ],
            "limit": [
                {{"name": "Food name", "limit": "Maximum consumption", "reason": "Why to limit"}}
            ]
        }},
        "sample_daily_meal_plan": {{
            "breakfast": "Specific meal with timing",
            "mid_morning_snack": "Specific snack with timing",
            "lunch": "Specific meal with timing",
            "afternoon_snack": "Specific snack with timing",
            "dinner": "Specific meal with timing"
        }},
        "nutritional_guidelines": {{
            "daily_calories": "Target calories",
            "protein_grams": "Daily protein target",
            "healthy_fats": "Guidelines for healthy fats",
            "carbohydrates": "Complex carbs recommendation"
        }}
    }},
    "exercise_schedule": {{
        "introduction": "Brief overview of exercise recommendations",
        "weekly_schedule": {{
            "monday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "tuesday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "wednesday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "thursday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "friday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "saturday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}},
            "sunday": {{"type": "Exercise type", "duration": "Minutes", "intensity": "Low/Medium/High", "notes": "Any precautions"}}
        }},
        "warm_up_cool_down": "Standard warm-up and cool-down routine",
        "progression_tips": "How to gradually increase intensity",
        "warning_signs": "Stop exercise if experiencing these symptoms"
    }},
    "medical_precautions": {{
        "emergency_warning_signs": ["Sign 1", "Sign 2", "Sign 3"],
        "medication_reminders": "When and how to take medications",
        "doctor_visit_frequency": "Recommended check-up schedule",
        "lab_tests_recommended": ["Test 1", "Test 2"],
        "lifestyle_modifications": ["Modification 1", "Modification 2"],
        "stress_management": "Techniques for stress reduction",
        "sleep_hygiene": "Tips for better sleep quality",
        "monitoring_parameters": "What metrics to track daily/weekly",
        "avoided_activities": ["Activity 1", "Activity 2"],
        "important_notes": "Additional critical health information"
    }}
}}

Ensure all recommendations are:
1. Specific to the patient's condition
2. Medically sound and evidence-based
3. Practically achievable
4. Empathetic and motivating
5. Safe given their medical history
"""
        return prompt
    
    def _parse_gemini_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse and validate the Gemini response
        """
        try:
            # Try to extract JSON from response
            # Sometimes Gemini wraps JSON with markdown code blocks
            if '```json' in response_text:
                json_str = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                json_str = response_text.split('```')[1].split('```')[0].strip()
            else:
                json_str = response_text
            
            # Parse JSON
            data = json.loads(json_str)
            
            # Validate structure
            required_keys = ['diet_chart', 'exercise_schedule', 'medical_precautions']
            if not all(key in data for key in required_keys):
                logger.warning("Gemini response missing some expected keys")
            
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {str(e)}")
            # Return default structure if parsing fails
            return {
                'diet_chart': {'error': 'Failed to parse diet recommendations'},
                'exercise_schedule': {'error': 'Failed to parse exercise recommendations'},
                'medical_precautions': {'error': 'Failed to parse medical precautions'}
            }
    
    def generate_diet_chart_html(self, diet_data: Dict[str, Any]) -> str:
        """
        Convert diet chart JSON to HTML table format
        """
        try:
            html = '<div class="diet-chart-container">'
            
            # Introduction
            if 'introduction' in diet_data:
                html += f'<p class="intro">{diet_data["introduction"]}</p>'
            
            # Food Categories
            if 'food_categories' in diet_data:
                categories = diet_data['food_categories']
                
                for category_key, category_name in [
                    ('highly_recommended', 'Highly Recommended Foods'),
                    ('moderately_recommended', 'Moderately Recommended Foods'),
                    ('limit', 'Foods to Limit'),
                    ('avoid', 'Foods to Avoid'),
                ]:
                    if category_key in categories:
                        html += f'<h4 class="category-title">{category_name}</h4>'
                        html += '<table class="table table-sm table-striped">'
                        html += '<thead><tr><th>Food</th><th>Details</th></tr></thead>'
                        html += '<tbody>'
                        
                        for item in categories[category_key]:
                            html += '<tr>'
                            html += f'<td><strong>{item.get("name", "N/A")}</strong></td>'
                            
                            if category_key == 'avoid':
                                details = f'<strong>Alternative:</strong> {item.get("alternative", "N/A")}'
                            elif category_key == 'limit':
                                details = f'{item.get("limit", "N/A")} - {item.get("reason", "N/A")}'
                            else:
                                details = f'{item.get("benefits", "N/A")} | Serving: {item.get("serving", "N/A")}'
                            
                            html += f'<td>{details}</td></tr>'
                        
                        html += '</tbody></table>'
            
            # Sample Daily Meal Plan
            if 'sample_daily_meal_plan' in diet_data:
                html += '<h4 class="category-title">Sample Daily Meal Plan</h4>'
                html += '<table class="table table-sm">'
                html += '<thead><tr><th>Meal Time</th><th>Food</th></tr></thead>'
                html += '<tbody>'
                
                for meal_time, food in diet_data['sample_daily_meal_plan'].items():
                    meal_label = meal_time.replace('_', ' ').title()
                    html += f'<tr><td><strong>{meal_label}</strong></td><td>{food}</td></tr>'
                
                html += '</tbody></table>'
            
            # Nutritional Guidelines
            if 'nutritional_guidelines' in diet_data:
                html += '<h4 class="category-title">Nutritional Guidelines</h4>'
                html += '<ul class="nutritional-guidelines">'
                
                for guideline, value in diet_data['nutritional_guidelines'].items():
                    label = guideline.replace('_', ' ').title()
                    html += f'<li><strong>{label}:</strong> {value}</li>'
                
                html += '</ul>'
            
            html += '</div>'
            return html
            
        except Exception as e:
            logger.error(f"Error generating diet HTML: {str(e)}")
            return '<p class="error">Unable to generate diet chart HTML</p>'
    
    def generate_exercise_html(self, exercise_data: Dict[str, Any]) -> str:
        """
        Convert exercise schedule JSON to HTML format
        """
        try:
            html = '<div class="exercise-schedule-container">'
            
            if 'introduction' in exercise_data:
                html += f'<p class="intro">{exercise_data["introduction"]}</p>'
            
            if 'weekly_schedule' in exercise_data:
                html += '<h4 class="category-title">Weekly Exercise Schedule</h4>'
                html += '<table class="table table-sm table-striped">'
                html += '<thead><tr><th>Day</th><th>Exercise Type</th><th>Duration</th><th>Intensity</th><th>Notes</th></tr></thead>'
                html += '<tbody>'
                
                for day, details in exercise_data['weekly_schedule'].items():
                    day_label = day.title()
                    html += '<tr>'
                    html += f'<td><strong>{day_label}</strong></td>'
                    html += f'<td>{details.get("type", "N/A")}</td>'
                    html += f'<td>{details.get("duration", "N/A")}</td>'
                    html += f'<td><span class="badge badge-info">{details.get("intensity", "N/A")}</span></td>'
                    html += f'<td>{details.get("notes", "-")}</td>'
                    html += '</tr>'
                
                html += '</tbody></table>'
            
            if 'warm_up_cool_down' in exercise_data:
                html += f'<div class="alert alert-info"><strong>Warm-up & Cool-down:</strong> {exercise_data["warm_up_cool_down"]}</div>'
            
            if 'warning_signs' in exercise_data:
                html += '<div class="alert alert-danger"><strong>⚠️ Stop exercising if:</strong> {}</div>'.format(
                    exercise_data['warning_signs']
                )
            
            html += '</div>'
            return html
            
        except Exception as e:
            logger.error(f"Error generating exercise HTML: {str(e)}")
            return '<p class="error">Unable to generate exercise schedule HTML</p>'
    
    def generate_precautions_html(self, precautions_data: Dict[str, Any]) -> str:
        """
        Convert medical precautions JSON to HTML format
        """
        try:
            html = '<div class="precautions-container">'
            
            if 'emergency_warning_signs' in precautions_data:
                html += '<h4 class="text-danger">🚨 Emergency Warning Signs</h4>'
                html += '<ul class="warning-signs">'
                for sign in precautions_data['emergency_warning_signs']:
                    html += f'<li>{sign}</li>'
                html += '</ul>'
            
            if 'medication_reminders' in precautions_data:
                html += f'<div class="alert alert-warning"><strong>💊 Medication Reminders:</strong> {precautions_data["medication_reminders"]}</div>'
            
            if 'doctor_visit_frequency' in precautions_data:
                html += f'<div class="alert alert-info"><strong>👨‍⚕️ Doctor Visits:</strong> {precautions_data["doctor_visit_frequency"]}</div>'
            
            if 'monitoring_parameters' in precautions_data:
                html += f'<div class="alert alert-secondary"><strong>📊 Monitoring:</strong> {precautions_data["monitoring_parameters"]}</div>'
            
            if 'lifestyle_modifications' in precautions_data:
                html += '<h5>Lifestyle Modifications</h5>'
                html += '<ul>'
                for mod in precautions_data['lifestyle_modifications']:
                    html += f'<li>{mod}</li>'
                html += '</ul>'
            
            if 'avoided_activities' in precautions_data:
                html += '<h5 class="text-danger">Activities to Avoid</h5>'
                html += '<ul>'
                for activity in precautions_data['avoided_activities']:
                    html += f'<li>{activity}</li>'
                html += '</ul>'
            
            html += '</div>'
            return html
            
        except Exception as e:
            logger.error(f"Error generating precautions HTML: {str(e)}")
            return '<p class="error">Unable to generate precautions HTML</p>'
