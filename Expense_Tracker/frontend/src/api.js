import axios from 'axios';

const API = axios.create({
    baseURL: 'http://localhost:8000',
});

export const login = (data) => API.post('/login', data);
export const register = (data) => API.post('/register', data);
export const fetchContent = () => API.get('/content');
export const uploadContent = (formData) => API.post('/content', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
});