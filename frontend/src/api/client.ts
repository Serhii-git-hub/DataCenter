import * as axios from "axios";
import type {AxiosInstance, InternalAxiosRequestConfig} from "axios";

const client: AxiosInstance = axios.create({baseURL:"http://localhost:8000"})

client.interceptors.request.use((config: InternalAxiosRequestConfig): InternalAxiosRequestConfig  => {
    const token: string | null = localStorage.getItem("token")
    if(token){
        config.headers.Authorization = `Bearer ${token}`
    }
    return config;
});

client.interceptors.response.use(
    (response) => response,
    (error) => {
        const isLoginRequest = error.config?.url?.includes("/auth/login");
        if(error.response?.status === 401 && !isLoginRequest) {
            localStorage.removeItem("token");
            window.location.href = "/login";
        }
        return Promise.reject(error);
    }
);

export default client;



