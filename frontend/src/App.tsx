import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "./components/AppLayout";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContex.tsx";
import CategoriesPage from "./pages/CategoriesPage";
import LoginPage from "./pages/LoginPage";
import OperationsPage from "./pages/OperationsPage";
import PartsPage from "./pages/PartsPage";
import ReportsPage from "./pages/ReportsPage";
import RequestsPage from "./pages/RequestPage.tsx";
import SuppliersPage from "./pages/SuppliersPage";

import UsersPage from "./pages/UsersPage";

export default function App() {
    return (
        <BrowserRouter>
            <AuthProvider>
                <Routes>
                    <Route path="/login" element={<LoginPage />} />
                    <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
                        <Route index element={<Navigate to="/parts" replace />} />
                        <Route path="parts" element={<PartsPage />} />
                        <Route path="requests" element={<RequestsPage />} />
                        <Route path="operations" element={<OperationsPage />} />
                        <Route path="reports" element={<ReportsPage />} />
                        <Route path="categories" element={<ProtectedRoute roles={["admin"]}><CategoriesPage /></ProtectedRoute>} />
                        <Route path="suppliers" element={<ProtectedRoute roles={["admin", "storekeeper"]}><SuppliersPage /></ProtectedRoute>} />
                        <Route path="users" element={<ProtectedRoute roles={["admin"]}><UsersPage /></ProtectedRoute>} />
                    </Route>
                </Routes>
            </AuthProvider>
        </BrowserRouter>
    );
}