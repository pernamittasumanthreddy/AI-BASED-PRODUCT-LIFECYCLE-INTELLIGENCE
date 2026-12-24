import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { MotionConfig } from "framer-motion";
import { AuthProvider, useAuth } from "./app/AuthContext";
import { ThemeProvider } from "./app/ThemeContext";
import { ToastProvider } from "./app/ToastContext";
import AppLayout from "./layouts/AppLayout";
import LandingPage from "./pages/LandingPage";
import { LoginPage, RegisterPage } from "./pages/AuthPages";
import RoleDashboardPage from "./dashboards/RoleDashboardPage";
import ProductsPage from "./pages/ProductsPage";
import ProductDetailPage from "./pages/ProductDetailPage";
import LifecycleLedgerPage from "./pages/LifecycleLedgerPage";
import ComponentsMaterialsPage from "./pages/ComponentsMaterialsPage";
import MaintenancePage from "./pages/MaintenancePage";
import IntelligenceStudioPage from "./pages/IntelligenceStudioPage";
import RecommendationsPage from "./pages/RecommendationsPage";
import CircularityPage from "./pages/CircularityPage";
import SustainabilityPage from "./pages/SustainabilityPage";
import ReportsPage from "./pages/ReportsPage";
import AdminPage from "./pages/AdminPage";
import NotificationsPage from "./pages/NotificationsPage";
import NotFoundPage from "./pages/NotFoundPage";
import { ErrorBoundary } from "./components/ErrorBoundary";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-ivory-100 dark:bg-charcoal-950 font-mono text-xs text-sage-500">
        Loading workspace...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <ThemeProvider>
        <ToastProvider>
          <AuthProvider>
            <ErrorBoundary>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              <Route
                path="/app"
                element={
                  <ProtectedRoute>
                    <AppLayout />
                  </ProtectedRoute>
                }
              >
                <Route index element={<Navigate to="/app/dashboard" replace />} />
                <Route path="dashboard" element={<RoleDashboardPage />} />
                <Route path="products" element={<ProductsPage />} />
                <Route path="products/:id" element={<ProductDetailPage />} />
                <Route path="lifecycle" element={<LifecycleLedgerPage />} />
                <Route path="components" element={<ComponentsMaterialsPage />} />
                <Route path="maintenance" element={<MaintenancePage />} />
                <Route path="intelligence" element={<IntelligenceStudioPage />} />
                <Route path="recommendations" element={<RecommendationsPage />} />
                <Route path="circularity" element={<CircularityPage />} />
                <Route path="sustainability" element={<SustainabilityPage />} />
                <Route path="reports" element={<ReportsPage />} />
                <Route path="admin" element={<AdminPage />} />
                <Route path="notifications" element={<NotificationsPage />} />
              </Route>

              <Route path="*" element={<NotFoundPage />} />
            </Routes>
            </ErrorBoundary>
          </AuthProvider>
        </ToastProvider>
      </ThemeProvider>
    </MotionConfig>
  );
}
