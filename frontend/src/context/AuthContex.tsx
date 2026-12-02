import {createContext, useEffect, useContext, useState} from 'react'
import type {ReactNode} from "react"
import {getMe, login} from '../api/api.ts'
import type {User} from "../types"

interface AuthValue{
    user: User | null;
    loading: boolean;
    signIn: (username: string, password: string) => Promise<void>;
    logout: () => void
}

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({children}: {children: ReactNode}){
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(()=>{
        if(!localStorage.getItem('token')){
            setLoading(false);
            return;
        }
        getMe()
            .then(setUser)
            .catch(() => localStorage.removeItem('token'))
            .finally(() => setLoading(false));
    }, []);

    const signIn = async(username: string, password: string) => {
        const token = await login(username, password);
        localStorage.setItem("token", token);
        setUser(await getMe());
    }

    const logout = () => {
        localStorage.removeItem("token");
        setUser(null);
    };

     return (
         <AuthContext.Provider value={{user, loading, signIn, logout }}>
             {children}
         </AuthContext.Provider>
     )
}

export function useAuth(): AuthValue {
    const ctx = useContext(AuthContext);
    if(!ctx) throw new Error("useAuth must be used within the AuthProvider");
    return ctx;
}

