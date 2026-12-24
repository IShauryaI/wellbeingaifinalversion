import axios from 'axios';

const API_URL = import.meta.env.VITE_ACCOUNTS_URL ?? 'http://localhost:5001';
const RECOMMENDER_URL = import.meta.env.VITE_RECOMMENDER_URL ?? 'http://localhost:5002';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if it exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Add response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const errorCode = error.response?.data?.code;
      
      // Don't redirect for USER_NOT_FOUND (we want to show a specific error)
      if (errorCode !== 'USER_NOT_FOUND' && errorCode !== 'INVALID_PASSWORD') {
        // Clear token and redirect to login if unauthorized
        localStorage.removeItem('token');
        localStorage.removeItem('isPharmaRep');
        window.location.href = '/login';
      }
    } else if (error.response?.status === 422) {
      // Handle validation errors
      console.error('Validation error:', error.response.data);
    }
    return Promise.reject(error);
  }
);

export interface Review {
  medicine_name: string;
  condition?: string;
  rating: number;
  review_text: string;
  duration?: string;
  dosage?: string;
  age?: number;
  side_effects_text?: string;
  would_recommend?: boolean;
}

export const authApi = {
  login: async (email: string, password: string) => {
    try {
      const response = await api.post('/auth/login', { email, password });
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('isPharmaRep', response.data.is_pharma_rep);
      }
      return response.data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  },

  register: async (email: string, password: string, isPharmaRep: boolean = false, companyInfo?: any) => {
    try {
      const response = await api.post('/auth/register', {
        email,
        password,
        is_pharma_rep: isPharmaRep,
        company_name: companyInfo?.companyName,
        company_type: companyInfo?.companyType,
        registration_number: companyInfo?.registrationNumber,
        company_address: companyInfo?.companyAddress,
        contact_number: companyInfo?.contactNumber,
        website_url: companyInfo?.websiteUrl,
        company_description: companyInfo?.companyDescription
      });
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('isPharmaRep', response.data.is_pharma_rep);
      }
      return response.data;
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  },

  getCurrentUser: async () => {
    try {
      const response = await api.get('/auth/me');
      return response.data;
    } catch (error) {
      console.error('Get current user error:', error);
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('isPharmaRep');
    window.location.href = '/login';
  }
};

export const medicineApi = {
  // Get medicine insights for PharmaRep
  getInsights: async () => {
    const response = await api.get('/medicine/insights');
    return response.data;
  },

  // Get all medicine reviews
  getReviews: async () => {
    const response = await api.get('/medicine/reviews');
    return response.data;
  },

  // Add a new review
  addReview: async (review: Review) => {
    try {
      const response = await api.post('/medicine/review', review, {
        headers: {
          'Content-Type': 'application/json'
        }
      });
      return response.data;
    } catch (error: any) {
      console.error('Review submission error:', {
        status: error.response?.status,
        data: error.response?.data,
        message: error.message,
        stack: error.stack
      });
      throw error;
    }
  },
};

export interface SuggestedMedicine {
  name: string;
  reviews: number;
  average_rating: number;
  satisfied_percent: number;
}

export interface Suggestions {
  urgent: boolean;
  conditions: { condition: string; medicines: SuggestedMedicine[] }[];
  notice: string;
}

export const recommenderApi = {
  suggest: async (symptoms: string, allergies: string): Promise<Suggestions> => {
    const response = await api.post('/suggest', { symptoms, allergies }, { baseURL: RECOMMENDER_URL });
    return response.data;
  },
};
