import pandas as pd
import openai
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize OpenAI
openai.api_key = os.getenv('OPENAI_API_KEY')

def get_medicine_recommendation(data):
    """
    Get medicine recommendations based on questionnaire data and database
    """
    # Load the medicine database
    try:
        df = pd.read_excel('dataset_drugnames.xlsx')
    except Exception as e:
        print(f"Error loading medicine database: {e}")
        return "Unable to access medicine database at the moment."
    
    # Prepare prompt for AI
    prompt = f"""
    Based on the following symptoms and conditions:
    {data}
    
    Please analyze the medicine database and recommend appropriate medications.
    Consider the following factors:
    1. Symptoms severity
    2. Patient's medical history
    3. Potential interactions
    4. Side effects
    
    Provide a detailed recommendation including:
    1. Primary medication
    2. Alternative options
    3. Important considerations
    4. Potential side effects to watch for
    """
    
    # Get AI recommendation
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def get_skincare_recommendation(data):
    """
    Get skincare recommendations based on skin type and concerns
    """
    prompt = f"""
    Based on the following skin profile:
    Skin Type: {data['skin_type']}
    Concerns: {data.get('concerns', 'None specified')}
    
    Please provide detailed skincare recommendations including:
    1. Cleansing routine
    2. Moisturizing products
    3. Treatment products
    4. Sun protection
    5. Lifestyle recommendations
    
    Consider:
    1. Skin type compatibility
    2. Product ingredients
    3. Application frequency
    4. Potential irritants to avoid
    """
    
    # Get AI recommendation
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def get_vitamin_recommendation(data):
    """
    Get vitamin and supplement recommendations based on health conditions and lifestyle
    """
    prompt = f"""
    Based on the following health profile:
    Health Conditions: {data.get('health_conditions', 'None specified')}
    Lifestyle Factors: {data.get('lifestyle_factors', 'None specified')}
    
    Please provide detailed vitamin and supplement recommendations including:
    1. Essential vitamins and minerals
    2. Recommended dosages
    3. Timing of supplementation
    4. Potential interactions
    5. Dietary recommendations
    
    Consider:
    1. Individual health conditions
    2. Lifestyle factors
    3. Age and gender
    4. Potential contraindications
    """
    
    # Get AI recommendation
    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content 