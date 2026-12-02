import type {ReactNode} from "react";
import type {Role} from "../types";
import {Spin} from "antd";
import {useAuth} from "../context/authcontex.tsx";
import {Navigate} from "react-router-dom";

interface Props{
    roles?: Role[];
    children?: ReactNode;
}

export default function ProtectedRoute({roles, children} : Props){
    const {loading, user} = useAuth();

    if (loading) return <Spin style ={{margin: 48}} />;
    if (!user) return <Navigate to="/login" replace />;
    if(roles && !roles.includes(user.role)) return <Navigate to="/" replace />

    return <>{children}</>;
}